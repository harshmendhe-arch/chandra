"use client";

import { Bell, Search, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";

export default function Header({ title, subtitle }: { title: string; subtitle?: string }) {
  const [now, setNow] = useState<string>("");

  useEffect(() => {
    const update = () =>
      setNow(
        new Date().toLocaleTimeString("en-GB", {
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
        }) + " UTC"
      );
    update();
    const t = setInterval(update, 1000);
    return () => clearInterval(t);
  }, []);

  return (
    <header className="sticky top-0 z-20 flex items-center justify-between gap-4 border-b border-line bg-base-900/80 px-5 py-4 backdrop-blur-md lg:px-8">
      <div>
        <h1 className="text-lg font-semibold text-white">{title}</h1>
        {subtitle && <p className="text-xs text-slate-400">{subtitle}</p>}
      </div>

      <div className="flex items-center gap-3">
        <div className="relative hidden md:block">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
          <input
            placeholder="Search regions, sites…"
            className="w-56 rounded-lg border border-line bg-base-800 py-2 pl-9 pr-3 text-sm text-slate-200 placeholder:text-slate-500 focus:border-accent/60 focus:outline-none"
          />
        </div>

        <div className="hidden items-center gap-2 rounded-lg border border-line bg-base-800 px-3 py-2 sm:flex">
          <span className="h-2 w-2 animate-pulseSoft rounded-full bg-accent-green" />
          <span className="font-mono text-xs text-slate-300">{now}</span>
        </div>

        <button className="btn-ghost !px-2.5" aria-label="Refresh">
          <RefreshCw className="h-4 w-4" />
        </button>

        <button className="relative btn-ghost !px-2.5" aria-label="Alerts">
          <Bell className="h-4 w-4" />
          <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-accent-red" />
        </button>

        <div className="flex items-center gap-2 rounded-lg border border-line bg-base-800 px-2 py-1.5">
          <div className="grid h-7 w-7 place-items-center rounded-full bg-accent/20 text-xs font-semibold text-accent">
            OP
          </div>
          <span className="hidden text-sm text-slate-200 sm:inline">Operator</span>
        </div>
      </div>
    </header>
  );
}
