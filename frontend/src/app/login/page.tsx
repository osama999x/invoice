"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { login } from "../../lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("admin@policalco.local");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      sessionStorage.setItem("policalco-admin", await login(email, password));
      router.push("/installs");
    } catch (err) {
      setError(err instanceof Error && err.message !== "unauthorized" ? err.message : "Email or password is wrong");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="grid min-h-screen bg-canvas lg:grid-cols-[1.1fr_0.9fr]">
      <section className="flex flex-col justify-end bg-brand px-8 py-12 text-white lg:px-16">
        <p className="rise text-sm font-semibold text-white/80">Invoice Organization</p>
        <h1 className="rise mt-2 max-w-md text-5xl font-bold" style={{ animationDelay: "60ms" }}>POLICALÇO license desk</h1>
        <p className="rise mt-4 max-w-md text-base leading-relaxed text-white/80" style={{ animationDelay: "120ms" }}>
          See every PC that opened the desktop app. Allow it, stop it, change its invoice limit, and add the people who can do that.
        </p>
      </section>
      <section className="grid place-items-center px-6 py-10">
        <form className="rise w-full max-w-md rounded-2xl border border-line bg-card p-7 shadow-sm" onSubmit={onSubmit}>
          <p className="text-lg font-bold text-brand">POLICALÇO</p>
          <h1 className="mt-1 text-2xl font-bold">Sign in</h1>
          <label className="mt-5 block text-sm font-bold">
            Email
            <input className="mt-1.5 w-full rounded-[10px] border border-line bg-canvas px-3 py-2.5" value={email} onChange={(event) => setEmail(event.target.value)} type="email" required />
          </label>
          <label className="mt-3 block text-sm font-bold">
            Password
            <input className="mt-1.5 w-full rounded-[10px] border border-line bg-canvas px-3 py-2.5" value={password} onChange={(event) => setPassword(event.target.value)} type="password" required />
          </label>
          {error ? <p className="mt-3 rounded-[10px] bg-danger-soft px-3 py-2 text-sm text-danger">{error}</p> : null}
          <button className="mt-4 w-full rounded-[10px] bg-brand px-3 py-2.5 font-bold text-white transition hover:bg-brand-hover disabled:opacity-60" type="submit" disabled={busy}>
            {busy ? "Signing in…" : "Sign in"}
          </button>
        </form>
      </section>
    </main>
  );
}
