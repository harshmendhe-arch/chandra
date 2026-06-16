"use client";

import clsx from "clsx";
import type { LucideIcon } from "lucide-react";
import { AlertTriangle, Loader2 } from "lucide-react";

/* --------------------------------- Card --------------------------------- */

export function Card({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return <div className={clsx("card", className)}>{children}</div>;
}

export function CardHeader({
  title,
  action,
  icon: Icon,
}: {
  title: string;
  action?: React.ReactNode;
  icon?: LucideIcon;
}) {
  return (
    <div className="flex items-center justify-between border-b border-line px-5 py-4">
      <div className="flex items-center gap-2">
        {Icon && <Icon className="h-4 w-4 text-accent" />}
        <h3 className="section-title">{title}</h3>
      </div>
      {action}
    </div>
  );
}

/* ------------------------------- StatCard ------------------------------- */

export function StatCard({
  label,
  value,
  unit,
  icon: Icon,
  tone = "accent",
  delta,
}: {
  label: string;
  value: string | number;
  unit?: string;
  icon?: LucideIcon;
  tone?: "accent" | "green" | "amber" | "red" | "violet";
  delta?: string;
}) {
  const toneMap: Record<string, string> = {
    accent: "text-accent bg-accent/15 ring-accent/30",
    green: "text-accent-green bg-emerald-500/10 ring-emerald-500/30",
    amber: "text-accent-amber bg-amber-500/10 ring-amber-500/30",
    red: "text-accent-red bg-red-500/10 ring-red-500/30",
    violet: "text-accent-violet bg-violet-500/10 ring-violet-500/30",
  };
  return (
    <Card className="card-pad">
      <div className="flex items-start justify-between">
        <div>
          <p className="stat-label">{label}</p>
          <p className="mt-2 stat-value">
            {value}
            {unit && <span className="ml-1 text-base font-normal text-slate-400">{unit}</span>}
          </p>
          {delta && <p className="mt-1 text-xs text-slate-500">{delta}</p>}
        </div>
        {Icon && (
          <div className={clsx("grid h-10 w-10 place-items-center rounded-lg ring-1", toneMap[tone])}>
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
    </Card>
  );
}

/* -------------------------------- Badge --------------------------------- */

const BADGE_TONES: Record<string, string> = {
  nominal: "bg-emerald-500/15 text-emerald-300",
  approved: "bg-emerald-500/15 text-emerald-300",
  final: "bg-emerald-500/15 text-emerald-300",
  ice: "bg-sky-500/15 text-sky-300",
  candidate: "bg-sky-500/15 text-sky-300",
  draft: "bg-slate-500/15 text-slate-300",
  warning: "bg-amber-500/15 text-amber-300",
  medium: "bg-amber-500/15 text-amber-300",
  idle: "bg-slate-500/15 text-slate-300",
  critical: "bg-red-500/15 text-red-300",
  rejected: "bg-red-500/15 text-red-300",
  high: "bg-red-500/15 text-red-300",
  low: "bg-emerald-500/15 text-emerald-300",
};

export function Badge({ value }: { value: string }) {
  const tone = BADGE_TONES[value.toLowerCase()] ?? "bg-slate-500/15 text-slate-300";
  return <span className={clsx("pill", tone)}>{value}</span>;
}

/* ------------------------------ MockNotice ------------------------------ */

export function MockNotice({ show }: { show: boolean }) {
  if (!show) return null;
  return (
    <div className="mb-4 flex items-center gap-2 rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-2.5 text-sm text-amber-200">
      <AlertTriangle className="h-4 w-4 shrink-0" />
      <span>
        Backend unreachable — showing simulated demo data. Start the FastAPI server to view
        live mission data.
      </span>
    </div>
  );
}

/* ------------------------------- Spinner -------------------------------- */

export function Loading({ label = "Loading mission data…" }: { label?: string }) {
  return (
    <div className="flex items-center justify-center gap-2 py-16 text-slate-400">
      <Loader2 className="h-5 w-5 animate-spin" />
      <span className="text-sm">{label}</span>
    </div>
  );
}

/* ------------------------------- Progress ------------------------------- */

export function ProgressBar({
  value,
  tone = "accent",
}: {
  value: number;
  tone?: "accent" | "green" | "amber" | "red";
}) {
  const colors: Record<string, string> = {
    accent: "bg-accent",
    green: "bg-accent-green",
    amber: "bg-accent-amber",
    red: "bg-accent-red",
  };
  return (
    <div className="h-2 w-full overflow-hidden rounded-full bg-base-700">
      <div
        className={clsx("h-full rounded-full transition-all", colors[tone])}
        style={{ width: `${Math.max(0, Math.min(100, value))}%` }}
      />
    </div>
  );
}
