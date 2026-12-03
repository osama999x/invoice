import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from database import init_db
import paths
from processor import handle_new_pdf


class PdfHandler(FileSystemEventHandler):
    def on_created(self, event):
        path = Path(event.src_path)
        if event.is_directory or path.suffix.lower() != ".pdf":
            return
        line = handle_new_pdf(path)
        if line:
            print(line)


def main():
    paths.refresh_paths()
    init_db()
    paths.INPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    for pdf in sorted(paths.INPUT_FOLDER.glob("*.pdf")):
        line = handle_new_pdf(pdf)
        if line:
            print(line)

    observer = Observer()
    observer.schedule(PdfHandler(), str(paths.INPUT_FOLDER), recursive=False)
    observer.start()
    print(f"Watching '{paths.INPUT_FOLDER}' ... press Ctrl+C to stop")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
