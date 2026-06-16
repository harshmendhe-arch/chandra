"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, Badge, MockNotice, ProgressBar, StatCard } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockLandingSites } from "@/lib/mock";
import type { LandingSite } from "@/lib/api";
import { Rocket, Sun, Activity, CheckCircle2, Crosshair } from "lucide-react";
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  Radar as RRadar,
  ResponsiveContainer,
} from "recharts";

export default function LandingPage() {
  const { data, isMock, reload } = useApi(api.landing.list, mockLandingSites, []);
  const sites = (data ?? mockLandingSites).slice().sort((a, b) => b.score - a.score);
  const [selected, setSelected] = useState<LandingSite | null>(null);
  const active = selected ?? sites[0];

  const approved = sites.filter((s) => s.status === "approved").length;
  const candidates = sites.filter((s) => s.status === "candidate").length;

  const radarData = active
    ? [
        { metric: "Score", value: active.score },
        { metric: "Flatness", value: Math.max(0, 100 - active.slope * 6) },
        { metric: "Smoothness", value: Math.max(0, 100 - active.roughness * 100) },
        { metric: "Illumination", value: active.illumination },
      ]
    : [];

  return (
    <PageShell title="Landing Site Selection" subtitle="Multi-criteria scoring of candidate touchdown zones">
      <MockNotice show={isMock} />

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard label="Candidate Sites" value={sites.length} icon={Crosshair} tone="accent" />
        <StatCard label="Approved" value={approved} icon={CheckCircle2} tone="green" />
        <StatCard label="Under Review" value={candidates} icon={Activity} tone="amber" />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Site list */}
        <Card className="lg:col-span-2">
          <CardHeader
            title="Ranked Candidates"
            icon={Rocket}
            action={
              <button className="btn-ghost !py-1.5 !text-xs" onClick={reload}>
                Re-score
              </button>
            }
          />
          <div className="divide-y divide-line/60">
            {sites.map((s, i) => (
              <button
                key={s.id}
                onClick={() => setSelected(s)}
                className={`flex w-full items-center gap-4 px-5 py-4 text-left transition-colors hover:bg-base-750 ${
                  active?.id === s.id ? "bg-base-750" : ""
                }`}
              >
                <div className="grid h-9 w-9 place-items-center rounded-lg bg-base-700 text-sm font-semibold text-slate-300">
                  {i + 1}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <p className="truncate font-medium text-slate-100">{s.name}</p>
                    <Badge value={s.status} />
                  </div>
                  <p className="font-mono text-xs text-slate-500">
                    {s.lat.toFixed(2)}°, {s.lon.toFixed(2)}° · slope {s.slope}° · illum {s.illumination}%
                  </p>
                </div>
                <div className="w-28 shrink-0">
                  <div className="mb-1 flex justify-between text-xs">
                    <span className="text-slate-500">Score</span>
                    <span className="font-semibold text-slate-200">{s.score}</span>
                  </div>
                  <ProgressBar value={s.score} tone={s.score > 80 ? "green" : s.score > 65 ? "accent" : "amber"} />
                </div>
              </button>
            ))}
          </div>
        </Card>

        {/* Detail panel */}
        <Card>
          <CardHeader title="Suitability Profile" icon={Sun} />
          {active && (
            <div className="card-pad">
              <h4 className="text-lg font-semibold text-white">{active.name}</h4>
              <p className="font-mono text-xs text-slate-500">
                {active.lat.toFixed(4)}°, {active.lon.toFixed(4)}°
              </p>

              <div className="my-2 h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={radarData} cx="50%" cy="50%" outerRadius="75%">
                    <PolarGrid stroke="#223049" />
                    <PolarAngleAxis dataKey="metric" tick={{ fill: "#94a3b8", fontSize: 11 }} />
                    <RRadar dataKey="value" stroke="#38bdf8" fill="#38bdf8" fillOpacity={0.35} />
                  </RadarChart>
                </ResponsiveContainer>
              </div>

              <dl className="space-y-2 text-sm">
                <Row label="Suitability Score" value={`${active.score}/100`} />
                <Row label="Mean Slope" value={`${active.slope}°`} />
                <Row label="Roughness Index" value={active.roughness.toFixed(2)} />
                <Row label="Illumination" value={`${active.illumination}%`} />
              </dl>

              <button
                className="btn-primary mt-4 w-full"
                disabled={active.status === "approved"}
              >
                <CheckCircle2 className="h-4 w-4" />
                {active.status === "approved" ? "Approved" : "Approve Site"}
              </button>
            </div>
          )}
        </Card>
      </section>
    </PageShell>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between border-b border-line/50 py-1.5">
      <dt className="text-slate-400">{label}</dt>
      <dd className="font-medium text-slate-200">{value}</dd>
    </div>
  );
}
