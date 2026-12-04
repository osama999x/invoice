"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { Shell } from "../../components/shell";
import { InstallRow, listInstalls, updateLicense } from "../../lib/api";

type StatusFilter = "all" | InstallRow["status"];
const FILTERS: StatusFilter[] = ["all", "pending", "trial", "allowed", "stopped"];

export default function InstallsPage() {
  const router = useRouter();
  const [token, setToken] = useState("");
  const [rows, setRows] = useState<InstallRow[]>([]);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<StatusFilter>("all");
  const [selectedId, setSelectedId] = useState("");
  const [limits, setLimits] = useState<Record<string, string>>({});
  const [busyId, setBusyId] = useState("");
  const [copied, setCopied] = useState(false);

  async function load(current: string) {
    try {
      const next = await listInstalls(current);
      setRows(next);
      setLimits((currentLimits) => {
        const merged = { ...currentLimits };
        for (const row of next) {
          if (merged[row.installId] === undefined) merged[row.installId] = String(row.invoiceLimit);
        }
        return merged;
      });
      setError("");
      setSelectedId((currentId) => currentId || next[0]?.installId || "");
    } catch (err) {
      if (err instanceof Error && err.message === "unauthorized") {
        sessionStorage.removeItem("policalco-admin");
        router.push("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Could not load PCs");
    }
  }

  useEffect(() => {
    const saved = sessionStorage.getItem("policalco-admin") || "";
    if (!saved) {
      router.push("/login");
      return;
    }
    setToken(saved);
    load(saved);
    const timer = window.setInterval(() => load(saved), 10000);
    return () => window.clearInterval(timer);
  }, [router]);

  const visible = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return rows.filter((row) => {
      const matchesFilter = filter === "all" || row.status === filter;
      const haystack = `${row.computerName} ${row.osVersion} ${row.lastIp} ${row.installId}`.toLowerCase();
      return matchesFilter && (!needle || haystack.includes(needle));
    });
  }, [rows, query, filter]);

  const selected = rows.find((row) => row.installId === selectedId) || visible[0] || null;
  const counts = {
    all: rows.length,
    pending: rows.filter((row) => row.status === "pending").length,
    trial: rows.filter((row) => row.status === "trial").length,
    allowed: rows.filter((row) => row.status === "allowed").length,
    stopped: rows.filter((row) => row.status === "stopped").length,
    used: rows.reduce((sum, row) => sum + row.usedCount, 0),
  };

  async function save(row: InstallRow, changes: { status?: InstallRow["status"]; invoiceLimit?: number }) {
    setError("");
    setBusyId(row.installId);
    try {
      await updateLicense(token, row.installId, changes);
      await load(token);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update this PC");
    } finally {
      setBusyId("");
    }
  }

  function onLimit(event: FormEvent, row: InstallRow) {
    event.preventDefault();
    const invoiceLimit = Number(limits[row.installId]);
    if (!Number.isInteger(invoiceLimit) || invoiceLimit < 0 || invoiceLimit > 1000000) {
      setError("The limit must be a whole number from 0 to 1,000,000.");
      return;
    }
    save(row, { invoiceLimit });
  }

  return (
    <Shell title="Licenses" subtitle="Every computer that has opened POLICALÇO Invoice Organization.">
      <section className="mb-4 grid grid-cols-2 gap-3 xl:grid-cols-5">
        {[
          ["Installed PCs", counts.all],
          ["Waiting", counts.pending],
          ["On trial", counts.trial],
          ["Allowed", counts.allowed],
          ["Invoices used", counts.used],
        ].map(([label, value], index) => (
          <article key={String(label)} className="rise min-h-[92px] rounded-2xl border border-line bg-card px-4 py-3.5" style={{ animationDelay: `${index * 50}ms` }}>
            <span className="text-xs font-bold text-muted">{label}</span>
            <strong className="mt-2 block text-[26px]">{value}</strong>
          </article>
        ))}
      </section>
      {error ? <p className="mb-3 rounded-[10px] bg-danger-soft px-3 py-2 text-sm text-danger">{error}</p> : null}
      <div className="mb-4 flex flex-col gap-3 xl:flex-row xl:items-center">
        <input
          className="w-full rounded-[10px] border border-line bg-card px-3 py-2.5"
          value={query}
          placeholder="Search computer, Windows version, IP, or install id"
          onChange={(event) => setQuery(event.target.value)}
        />
        <div className="flex flex-wrap gap-1.5">
          {FILTERS.map((item) => (
            <button
              key={item}
              type="button"
              onClick={() => setFilter(item)}
              className={`rounded-full px-3 py-1.5 text-xs font-bold capitalize transition ${filter === item ? "bg-brand text-white" : "border border-line bg-card hover:border-brand"}`}
            >
              {item} {counts[item]}
            </button>
          ))}
        </div>
      </div>
      <div className="grid items-start gap-3.5 xl:grid-cols-[1.4fr_0.8fr]">
        <section className="flex flex-col gap-2.5">
          {rows.length > 0 && visible.length === 0 ? (
            <div className="rounded-2xl border border-line bg-card px-4 py-8 text-center">
              <h2 className="text-lg font-bold">No PC matches</h2>
              <p className="mt-1 text-sm text-muted">Try another name, IP, or status.</p>
            </div>
          ) : null}
          {visible.map((row, index) => (
            <button
              key={row.installId}
              type="button"
              onClick={() => setSelectedId(row.installId)}
              className={`rise rounded-2xl border bg-card px-4 py-3.5 text-left transition ${selected?.installId === row.installId ? "border-brand shadow-[0_0_0_3px_var(--color-brand-soft)]" : "border-line hover:-translate-y-0.5"}`}
              style={{ animationDelay: `${index * 40}ms` }}
            >
              <div className="flex items-center justify-between gap-2">
                <strong>{row.computerName || "Unknown PC"}</strong>
                <StatusPill status={row.status} />
              </div>
              <div className="mt-2 flex flex-wrap gap-x-3 text-sm text-muted">
                <span>{row.osVersion || "Windows"}</span>
                <span>{row.lastIp || "No IP yet"}</span>
                <span className={isLive(row.lastSeenAt) ? "font-bold text-ok" : ""}>{seenLabel(row.lastSeenAt)}</span>
              </div>
              <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-canvas">
                <span className="grow block h-full bg-brand" style={{ width: `${meterWidth(row)}%` }} />
              </div>
              <p className="mt-2 text-sm text-muted">{row.usedCount} of {row.invoiceLimit} invoices · {row.remaining} left</p>
            </button>
          ))}
        </section>
        <aside className="rise rounded-2xl border border-line bg-card p-5" style={{ animationDelay: "80ms" }}>
          {selected ? (
            <Detail
              row={selected}
              busy={busyId === selected.installId}
              copied={copied}
              limit={limits[selected.installId] ?? String(selected.invoiceLimit)}
              onLimitChange={(value) => setLimits({ ...limits, [selected.installId]: value })}
              onCopy={() => {
                navigator.clipboard.writeText(selected.installId);
                setCopied(true);
              }}
              onSave={(changes) => save(selected, changes)}
              onSubmitLimit={(event) => onLimit(event, selected)}
            />
          ) : (
            <div className="py-6 text-center">
              <h2 className="text-xl font-bold">Waiting for the first install</h2>
              <p className="mt-2 text-sm leading-relaxed text-muted">Open the desktop app on a PC that points at this license server. That computer shows up here, already on a 30-invoice trial.</p>
            </div>
          )}
        </aside>
      </div>
    </Shell>
  );
}

function Detail({
  row, busy, copied, limit, onLimitChange, onCopy, onSave, onSubmitLimit,
}: {
  row: InstallRow;
  busy: boolean;
  copied: boolean;
  limit: string;
  onLimitChange: (value: string) => void;
  onCopy: () => void;
  onSave: (changes: { status?: InstallRow["status"]; invoiceLimit?: number }) => void;
  onSubmitLimit: (event: FormEvent) => void;
}) {
  const story = scenario(row);
  return (
    <>
      <div className="flex items-center justify-between gap-2">
        <StatusPill status={row.status} />
        {isLive(row.lastSeenAt) ? <span className="text-xs font-bold text-ok">App was seen just now</span> : null}
      </div>
      <h2 className="mt-2 text-[22px] font-bold">{row.computerName || "Unknown PC"}</h2>
      <div className="mt-3 rounded-xl bg-canvas p-3">
        <strong>{story.title}</strong>
        <p className="mt-1 text-sm leading-relaxed text-muted">{story.body}</p>
      </div>
      <dl className="mt-4 grid grid-cols-2 gap-3 text-sm">
        <Fact label="Installed" value={when(row.createdAt || row.lastSeenAt)} />
        <Fact label="Last seen" value={when(row.lastSeenAt)} />
        <Fact label="Last IP" value={row.lastIp || "Not seen yet"} />
        <Fact label="System" value={row.osVersion || "Windows"} />
        <Fact label="Invoices" value={`${row.usedCount} used · ${row.remaining} left`} />
        <div>
          <dt className="text-xs font-bold text-muted">Install id</dt>
          <dd className="mt-1 font-semibold break-all">{row.installId}</dd>
          <button type="button" onClick={onCopy} className="mt-1 rounded-lg border border-line px-2 py-1 text-xs font-bold">{copied ? "Copied" : "Copy"}</button>
        </div>
      </dl>
      <div className="mt-4 flex flex-wrap gap-2">
        <button type="button" disabled={busy} onClick={() => onSave({ status: "allowed" })} className="rounded-[10px] bg-brand px-3 py-2 text-sm font-bold text-white transition hover:bg-brand-hover disabled:opacity-50">Allow</button>
        <button type="button" disabled={busy} onClick={() => onSave({ status: "trial" })} className="rounded-[10px] border border-line px-3 py-2 text-sm font-bold disabled:opacity-50">Trial</button>
        <button type="button" disabled={busy} onClick={() => onSave({ status: "pending" })} className="rounded-[10px] border border-line px-3 py-2 text-sm font-bold disabled:opacity-50">Hold</button>
        <button
          type="button"
          disabled={busy}
          onClick={() => {
            if (window.confirm(`Stop ${row.computerName || "this PC"}? It will not file new invoices.`)) onSave({ status: "stopped" });
          }}
          className="rounded-[10px] bg-danger-soft px-3 py-2 text-sm font-bold text-danger disabled:opacity-50"
        >
          Stop
        </button>
      </div>
      <form className="mt-3 flex gap-2" onSubmit={onSubmitLimit}>
        <input aria-label="Invoice limit" value={limit} inputMode="numeric" onChange={(event) => onLimitChange(event.target.value)} className="w-28 rounded-[10px] border border-line bg-canvas px-3 py-2" />
        <button type="submit" disabled={busy} className="rounded-[10px] bg-brand px-3 py-2 text-sm font-bold text-white disabled:opacity-50">Set limit</button>
      </form>
      <div className="mt-2 flex flex-wrap gap-2">
        {[30, 100, 500, 1000].map((preset) => (
          <button key={preset} type="button" disabled={busy} onClick={() => onSave({ invoiceLimit: preset })} className="rounded-lg border border-line px-2 py-1 text-xs font-bold disabled:opacity-50">
            {preset}
          </button>
        ))}
      </div>
    </>
  );
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-xs font-bold text-muted">{label}</dt>
      <dd className="mt-1 font-semibold break-all">{value}</dd>
    </div>
  );
}

function StatusPill({ status }: { status: InstallRow["status"] }) {
  const tone = {
    trial: "bg-brand-soft text-brand",
    allowed: "bg-ok-soft text-ok",
    pending: "bg-warn-soft text-warn",
    stopped: "bg-danger-soft text-danger",
  }[status];
  return <span className={`rounded-full px-2 py-0.5 text-xs font-bold capitalize ${tone}`}>{status}</span>;
}

function meterWidth(row: InstallRow) {
  if (row.invoiceLimit <= 0) return row.usedCount > 0 ? 100 : 0;
  return Math.min(100, Math.round((row.usedCount / row.invoiceLimit) * 100));
}

function isLive(iso: string) {
  return Date.now() - new Date(iso).getTime() < 3 * 60 * 1000;
}

function seenLabel(iso: string) {
  const minutes = Math.max(0, Math.round((Date.now() - new Date(iso).getTime()) / 60000));
  if (minutes < 3) return "Open now";
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 48) return `${hours} h ago`;
  return `${Math.round(hours / 24)} d ago`;
}

function when(iso: string) {
  const date = new Date(iso);
  return Number.isNaN(date.getTime()) ? "Unknown" : date.toLocaleString();
}

function scenario(row: InstallRow) {
  if (row.status === "pending") {
    return { title: "Waiting for a license", body: "This PC opened the app after another install already took the automatic trial. It stays open, and it will not file invoices until you choose Trial or Allow." };
  }
  if (row.status === "stopped") {
    return { title: "Stopped", body: "You stopped this PC. The desktop app stays installed, and new invoices are refused until you allow it again." };
  }
  if (row.remaining <= 0) {
    return { title: "Invoice limit reached", body: `This PC has used ${row.usedCount} of ${row.invoiceLimit}. Raise the limit, or new invoices stay paused.` };
  }
  if (row.status === "trial") {
    return { title: "Trial is running", body: `${row.remaining} invoices are left in this trial. The count stays on the server, so deleting the local database does not reset it.` };
  }
  return { title: "Licensed", body: `This PC can file invoices until it reaches ${row.invoiceLimit}. ${row.remaining} are left.` };
}
