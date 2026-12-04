"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Shell } from "../../components/shell";
import { AdminRow, createAdmin, currentAdmin, listAdmins, updateAdmin } from "../../lib/api";

export default function AdminsPage() {
  const router = useRouter();
  const [token, setToken] = useState("");
  const [me, setMe] = useState<AdminRow | null>(null);
  const [rows, setRows] = useState<AdminRow[]>([]);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({ name: "", email: "", password: "", role: "admin" as AdminRow["role"] });

  async function load(current: string) {
    try {
      const [self, admins] = await Promise.all([currentAdmin(current), listAdmins(current)]);
      setMe(self);
      setRows(admins);
      setError("");
    } catch (err) {
      if (err instanceof Error && err.message === "unauthorized") {
        sessionStorage.removeItem("policalco-admin");
        router.push("/login");
        return;
      }
      setError(err instanceof Error ? err.message : "Could not load admins");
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
  }, [router]);

  async function onCreate(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await createAdmin(token, form);
      setForm({ name: "", email: "", password: "", role: "admin" });
      setNotice("Admin added. They can sign in with that email and password.");
      await load(token);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create this admin");
    } finally {
      setBusy(false);
    }
  }

  async function change(row: AdminRow, changes: { role?: AdminRow["role"]; active?: boolean; password?: string }) {
    setError("");
    setNotice("");
    try {
      await updateAdmin(token, row.id, changes);
      setNotice(changes.password ? "Password updated." : "Admin updated.");
      await load(token);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update this admin");
    }
  }

  const owner = me?.role === "owner";

  return (
    <Shell title="Admins" subtitle="People who can open this desk and manage licenses.">
      <section className="mb-4 grid grid-cols-3 gap-3">
        {[
          ["Accounts", rows.length],
          ["Owners", rows.filter((row) => row.role === "owner" && row.active).length],
          ["Turned off", rows.filter((row) => !row.active).length],
        ].map(([label, value], index) => (
          <article key={String(label)} className="rise rounded-2xl border border-line bg-card px-4 py-3.5" style={{ animationDelay: `${index * 50}ms` }}>
            <span className="text-xs font-bold text-muted">{label}</span>
            <strong className="mt-2 block text-[26px]">{value}</strong>
          </article>
        ))}
      </section>
      {error ? <p className="mb-3 rounded-[10px] bg-danger-soft px-3 py-2 text-sm text-danger">{error}</p> : null}
      {notice ? <p className="mb-3 rounded-[10px] bg-ok-soft px-3 py-2 text-sm text-ok">{notice}</p> : null}
      <div className="grid items-start gap-3.5 xl:grid-cols-[0.85fr_1.15fr]">
        <form className="rise rounded-2xl border border-line bg-card p-5" onSubmit={onCreate}>
          <h2 className="text-lg font-bold">Add an admin</h2>
          <p className="mt-1 text-sm text-muted">
            {owner ? "An owner can add another owner or a normal admin." : "Only an owner can add people. You can still update your own password from your card."}
          </p>
          <label className="mt-4 block text-sm font-bold">
            Name
            <input required disabled={!owner} value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} className="mt-1.5 w-full rounded-[10px] border border-line bg-canvas px-3 py-2.5 disabled:opacity-50" />
          </label>
          <label className="mt-3 block text-sm font-bold">
            Email
            <input required disabled={!owner} type="email" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} className="mt-1.5 w-full rounded-[10px] border border-line bg-canvas px-3 py-2.5 disabled:opacity-50" />
          </label>
          <label className="mt-3 block text-sm font-bold">
            Password
            <input required disabled={!owner} minLength={8} type="password" value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })} className="mt-1.5 w-full rounded-[10px] border border-line bg-canvas px-3 py-2.5 disabled:opacity-50" />
          </label>
          <label className="mt-3 block text-sm font-bold">
            Role
            <select disabled={!owner} value={form.role} onChange={(event) => setForm({ ...form, role: event.target.value as AdminRow["role"] })} className="mt-1.5 w-full rounded-[10px] border border-line bg-canvas px-3 py-2.5 disabled:opacity-50">
              <option value="admin">Admin · licenses only</option>
              <option value="owner">Owner · licenses and admins</option>
            </select>
          </label>
          <button disabled={!owner || busy} className="mt-4 rounded-[10px] bg-brand px-3 py-2.5 text-sm font-bold text-white transition hover:bg-brand-hover disabled:opacity-50">
            {busy ? "Adding…" : "Add admin"}
          </button>
        </form>
        <section className="flex flex-col gap-2.5">
          {rows.map((row, index) => (
            <AdminCard key={row.id} row={row} mine={row.id === me?.id} owner={owner} delay={index * 40} onChange={(changes) => change(row, changes)} />
          ))}
        </section>
      </div>
    </Shell>
  );
}

function AdminCard({
  row, mine, owner, delay, onChange,
}: {
  row: AdminRow;
  mine: boolean;
  owner: boolean;
  delay: number;
  onChange: (changes: { role?: AdminRow["role"]; active?: boolean; password?: string }) => void;
}) {
  const [password, setPassword] = useState("");
  return (
    <article className="rise rounded-2xl border border-line bg-card p-4" style={{ animationDelay: `${delay}ms` }}>
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="font-bold">{row.name} {mine ? <span className="text-xs font-bold text-brand">You</span> : null}</h3>
          <p className="text-sm text-muted">{row.email}</p>
        </div>
        <span className={`rounded-full px-2 py-0.5 text-xs font-bold capitalize ${row.active ? "bg-ok-soft text-ok" : "bg-danger-soft text-danger"}`}>
          {row.active ? row.role : "off"}
        </span>
      </div>
      <p className="mt-2 text-xs text-muted">
        Last sign-in {row.lastLoginAt ? new Date(row.lastLoginAt).toLocaleString() : "never"} · added {new Date(row.createdAt).toLocaleDateString()}
      </p>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        {owner && !mine ? (
          <>
            <button type="button" className="rounded-lg border border-line px-2 py-1 text-xs font-bold" onClick={() => onChange({ role: row.role === "owner" ? "admin" : "owner" })}>
              Make {row.role === "owner" ? "admin" : "owner"}
            </button>
            <button type="button" className="rounded-lg bg-danger-soft px-2 py-1 text-xs font-bold text-danger" onClick={() => onChange({ active: !row.active })}>
              {row.active ? "Turn off" : "Turn on"}
            </button>
          </>
        ) : null}
        {(owner || mine) ? (
          <form
            className="flex gap-2"
            onSubmit={(event) => {
              event.preventDefault();
              if (password.length < 8) return;
              onChange({ password });
              setPassword("");
            }}
          >
            <input value={password} onChange={(event) => setPassword(event.target.value)} type="password" placeholder="New password" className="w-36 rounded-lg border border-line bg-canvas px-2 py-1 text-sm" />
            <button type="submit" className="rounded-lg border border-line px-2 py-1 text-xs font-bold">Set</button>
          </form>
        ) : null}
      </div>
    </article>
  );
}
