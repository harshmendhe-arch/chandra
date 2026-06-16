"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import clsx from "clsx";
import {
  LayoutDashboard,
  Mountain,
  Rocket,
  Radar,
  Route,
  Moon,
  Milestone,
  Telescope,
  Zap,
  Shield,
  Database,
  Satellite,
} from "lucide-react";

const NAV = [
  { href: "/", label: "Mission Overview", icon: LayoutDashboard },
  { href: "/terrain", label: "Terrain Analysis", icon: Mountain },
  { href: "/landing", label: "Landing Sites", icon: Rocket },
  { href: "/radar", label: "DFSAR Radar", icon: Radar },
  { href: "/rover", label: "Path Planning", icon: Route },
];

const ANALYSIS = [
  { href: "/psr", label: "PSR / Doubly-Shadowed", icon: Moon },
  { href: "/craters", label: "Crater Detection", icon: Milestone },
  { href: "/ice-detection", label: "Ice Detection", icon: Telescope },
  { href: "/predict", label: "AI Ice Prediction", icon: Zap },
  { href: "/ice-volume", label: "Ice Volume", icon: Database },
  { href: "/terrain-ice", label: "Terrain-Ice Score", icon: Shield },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 flex-col border-r border-line bg-base-850/90 backdrop-blur-md lg:flex">
      <div className="flex items-center gap-3 border-b border-line px-5 py-5">
        <div className="grid h-10 w-10 place-items-center rounded-lg bg-accent/15 ring-1 ring-accent/40">
          <Satellite className="h-5 w-5 text-accent" />
        </div>
        <div className="leading-tight">
          <p className="text-sm font-semibold text-white">Lunar Ice Explorer</p>
          <p className="text-[11px] uppercase tracking-wider text-slate-500">
            Chandrayaan-2 · ISRO
          </p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        <p className="px-3 pb-2 text-[10px] uppercase tracking-widest text-slate-600">
          Core Workflow
        </p>
        {NAV.map(({ href, label, icon: Icon }) => {
          const active = href === "/" ? pathname === "/" : pathname.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={clsx("nav-link", active && "nav-link-active")}
            >
              <Icon className="h-[18px] w-[18px]" />
              <span>{label}</span>
            </Link>
          );
        })}

        <p className="mt-5 px-3 pb-2 text-[10px] uppercase tracking-widest text-slate-600">
          Ice Analysis
        </p>
        {ANALYSIS.map(({ href, label, icon: Icon }) => {
          const active = pathname.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={clsx("nav-link", active && "nav-link-active")}
            >
              <Icon className="h-[18px] w-[18px]" />
              <span>{label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-line p-4">
        <div className="card card-pad !p-3">
          <div className="flex items-center gap-2">
            <span className="h-2 w-2 animate-pulseSoft rounded-full bg-accent-green" />
            <span className="text-xs text-slate-300">Backend connected</span>
          </div>
          <p className="mt-1 text-[11px] text-slate-500">
            FastAPI · DFSAR · OHRC · DEM
          </p>
        </div>
      </div>
    </aside>
  );
}
