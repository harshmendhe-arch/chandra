"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, MockNotice, ProgressBar, Badge } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockTerrainIceResult } from "@/lib/mock";
import { Shield, Play, Map, CheckCircle2, AlertTriangle } from "lucide-react";

export default function TerrainIcePage() {
  const [ran, setRan] = useState(false);
  const result = useApi(api.analysis.terrainIce, mockTerrainIceResult, [ran]);

  const r = result.data ?? mockTerrainIceResult;
  const total = (r.safe_pixels ?? 0) + (r.moderate_pixels ?? 0) + (r.unsuitable_pixels ?? 0);

  return (
    <PageShell
      title="Terrain-Ice Evaluation"
      subtitle="Composite terrain safety + ice proximity scoring for rover traverse planning"
    >
      <MockNotice show={result.isMock} />

      <div className="mb-6 flex flex-wrap items-center gap-3">
        <button className="btn-primary" onClick={() => setRan((v) => !v)}>
          <Play className="h-4 w-4" /> Run Evaluation
        </button>
        <Badge value={r.status} />
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Safe Zones (≥0.7)" value={r.safe_pixels?.toLocaleString() ?? "—"} icon={Shield} tone="green" />
        <StatCard label="Moderate (0.3-0.7)" value={r.moderate_pixels?.toLocaleString() ?? "—"} icon={AlertTriangle} tone="amber" />
        <StatCard label="Unsuitable (&lt;0.3)" value={r.unsuitable_pixels?.toLocaleString() ?? "—"} icon={AlertTriangle} tone="red" />
        <StatCard label="Mean Score" value={r.mean_score?.toFixed(2) ?? "—"} icon={CheckCircle2} tone="accent" />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-2">
        <Card>
          <CardHeader title="Score Distribution" icon={Shield} />
          <div className="card-pad space-y-5">
            {r.safe_pixels && (
              <div>
                <div className="mb-1 flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full bg-accent-green" />
                    <span className="text-slate-300">Safe (≥0.7)</span>
                  </span>
                  <span className="font-mono text-slate-200">{((r.safe_pixels / total) * 100).toFixed(1)}%</span>
                </div>
                <ProgressBar value={(r.safe_pixels / total) * 100} tone="green" />
              </div>
            )}
            {r.moderate_pixels && (
              <div>
                <div className="mb-1 flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full bg-accent-amber" />
                    <span className="text-slate-300">Moderate (0.3–0.7)</span>
                  </span>
                  <span className="font-mono text-slate-200">{((r.moderate_pixels / total) * 100).toFixed(1)}%</span>
                </div>
                <ProgressBar value={(r.moderate_pixels / total) * 100} tone="amber" />
              </div>
            )}
            {r.unsuitable_pixels && (
              <div>
                <div className="mb-1 flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full bg-accent-red" />
                    <span className="text-slate-300">Unsuitable (&lt;0.3)</span>
                  </span>
                  <span className="font-mono text-slate-200">{((r.unsuitable_pixels / total) * 100).toFixed(1)}%</span>
                </div>
                <ProgressBar value={(r.unsuitable_pixels / total) * 100} tone="red" />
              </div>
            )}
          </div>
        </Card>

        <Card>
          <CardHeader title="Evaluation Method" icon={Map} />
          <div className="card-pad space-y-3 text-sm">
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Inputs</p>
              <p className="text-slate-200">Hazard map + Slope map + Ice detection + Landing suitability</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Ice Proximity</p>
              <p className="text-slate-200">Distance transform from ice-positive cells (max 500 m influence)</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Weighting</p>
              <p className="text-slate-200">Base hazard safety (0.6) + 0.4 × ice proximity score</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Landing Boost</p>
              <p className="text-slate-200">Landing-suitable areas get minimum score of 0.8</p>
            </div>
          </div>
        </Card>
      </section>
    </PageShell>
  );
}
