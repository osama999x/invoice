"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { ReactNode, useEffect, useState } from "react";
import { AdminRow, apiUrl, currentAdmin } from "../lib/api";

export function Shell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [admin, setAdmin] = useState<AdminRow | null>(null);
  const [dark, setDark] = useState(false);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    const token = sessionStorage.getItem("policalco-admin") || "";
    if (!token) {
      router.push("/login");
      return;
    }
    currentAdmin(token)
      .then(setAdmin)
      .catch(() => {
        sessionStorage.removeItem("policalco-admin");
        router.push("/login");
      });
  }, [router]);

  function toggleTheme() {
    const next = !document.documentElement.classList.contains("dark");
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("policalco-theme", next ? "dark" : "light");
    setDark(next);
  }

  const links = [
    { href: "/installs", label: "Licenses" },
    { href: "/admins", label: "Admins" },
  ];

  return (
    <div className="grid min-h-screen grid-cols-1 bg-canvas text-ink md:grid-cols-[248px_1fr]">
      <aside className="flex flex-col gap-5 border-b border-line bg-card px-4 py-5 md:border-r md:border-b-0">
        <div className="rise">
          <p className="text-lg font-bold tracking-wide text-brand">POLICALÇO</p>
          <p className="text-xs font-semibold text-muted">Invoice Organization</p>
        </div>
        <nav className="flex gap-2 md:flex-col">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={`rounded-[10px] px-3 py-2.5 text-sm font-bold transition ${
                pathname === link.href ? "bg-brand-soft text-brand" : "text-ink hover:bg-brand-soft hover:text-brand"
              }`}
            >
              {link.label}
            </Link>
          ))}
          <a
            href={apiUrl("/docs")}
            target="_blank"
            rel="noreferrer"
            className="rounded-[10px] px-3 py-2.5 text-sm font-bold text-ink transition hover:bg-brand-soft hover:text-brand"
          >
            API docs
          </a>
        </nav>
        <div className="mt-auto hidden text-xs leading-relaxed text-muted md:block">
          The first PC that opens the desktop app gets a 30-invoice trial. Later PCs wait until an admin allows them.
        </div>
        <div className="flex items-center justify-between gap-3">
          <div className="min-w-0">
            <p className="truncate text-sm font-bold">{admin?.name || "Admin"}</p>
            <p className="truncate text-xs text-muted">{admin?.role || ""}</p>
          </div>
          <button type="button" onClick={toggleTheme} className="rounded-[10px] border border-line px-3 py-2 text-xs font-bold">
            {dark ? "Light" : "Dark"}
          </button>
        </div>
        <button
          type="button"
          className="rounded-[10px] border border-line px-3 py-2 text-sm font-semibold transition hover:border-brand hover:text-brand"
          onClick={() => {
            sessionStorage.removeItem("policalco-admin");
            router.push("/login");
          }}
        >
          Sign out
        </button>
      </aside>
      <main className="px-5 py-7 md:px-8">
        <header className="rise mb-5">
          <h1 className="text-[28px] font-bold">{title}</h1>
          <p className="mt-1 text-muted">{subtitle}</p>
        </header>
        {children}
      </main>
    </div>
  );
}
