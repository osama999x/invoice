import queue
import shutil
import threading
from pathlib import Path

from PySide6.QtCore import QObject, Signal
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from database import source_already_seen
from i18n import tr
import paths
from processor import handle_new_pdf


class InvoiceWorker(QObject):
    """Processes PDFs one at a time, off the UI thread and off the file watcher."""

    log_message = Signal(str)
    changed = Signal()
    active = Signal(bool)
    # Absolute path of the PDF currently being processed; empty string when idle.
    processing = Signal(str)

    def __init__(self):
        super().__init__()
        self._queue = queue.Queue()
        self._pending = set()
        self._lock = threading.Lock()
        self._inflight = 0
        self._thread = threading.Thread(target=self._run, name="invoice-worker", daemon=True)
        self._thread.start()

    def submit(self, path):
        """Queue one PDF.

        Returns "accepted", "processing" when this same file is already in
        progress, or "seen" when it was processed before.
        """
        path = Path(path)
        if path.exists() and source_already_seen(path):
            return "seen"
        try:
            key = str(path.resolve())
        except OSError:
            key = str(path)
        with self._lock:
            if key in self._pending:
                return "processing"
            self._pending.add(key)
            self._inflight += 1
            busy = self._inflight == 1
        if busy:
            self.active.emit(True)
        self._queue.put(path)
        return "accepted"

    def snapshot(self):
        """Read-only view of work still in flight. Does not change processing."""
        with self._lock:
            return {"inflight": self._inflight, "pending": list(self._pending)}

    def _run(self):
        while True:
            path = self._queue.get()
            path = Path(path)
            try:
                self.processing.emit(str(path.resolve()))
                result = handle_new_pdf(path)
                if result:
                    self.log_message.emit(result)
                self.changed.emit()
            except Exception as error:
                self.log_message.emit(tr("log.unexpected", name=path.name, error=error))
                self.changed.emit()
            finally:
                key = str(path.resolve())
                with self._lock:
                    self._pending.discard(key)
                    self._inflight = max(0, self._inflight - 1)
                    idle = self._inflight == 0
                self.processing.emit("")
                if idle:
                    self.active.emit(False)
                self._queue.task_done()


class EnqueuePdfHandler(FileSystemEventHandler):
    def __init__(self, worker):
        super().__init__()
        self.worker = worker

    def on_created(self, event):
        if event.is_directory:
            return
        path = Path(event.src_path)
        if path.suffix.lower() == ".pdf":
            self.worker.submit(path)

    def on_moved(self, event):
        if event.is_directory:
            return
        path = Path(event.dest_path)
        if path.suffix.lower() == ".pdf":
            self.worker.submit(path)


class FolderWatch:
    """Watches the input folder and hands new PDFs to the worker."""

    def __init__(self, worker):
        self.worker = worker
        self.observer = None

    @property
    def running(self):
        return self.observer is not None

    def start(self):
        if self.observer:
            return
        paths.INPUT_FOLDER.mkdir(parents=True, exist_ok=True)
        self.observer = Observer()
        self.observer.schedule(
            EnqueuePdfHandler(self.worker), str(paths.INPUT_FOLDER), recursive=False
        )
        self.observer.start()
        for pdf in sorted(paths.INPUT_FOLDER.glob("*.pdf")):
            self.worker.submit(pdf)

    def stop(self):
        if not self.observer:
            return
        self.observer.stop()
        self.observer.join(timeout=3)
        self.observer = None

    def restart(self):
        was_running = self.running
        self.stop()
        if was_running:
            self.start()


def stage_pdf(source):
    """Copy a PDF into the input folder. Leave the original where it was."""
    source = Path(source).resolve()
    paths.INPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    if source.parent == paths.INPUT_FOLDER.resolve():
        return source

    target = paths.INPUT_FOLDER / source.name
    counter = 1
    while target.exists():
        target = paths.INPUT_FOLDER / f"{source.stem}_{counter}{source.suffix}"
        counter += 1
    shutil.copy2(source, target)
    return target
