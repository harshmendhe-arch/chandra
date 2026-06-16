"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, MockNotice, ProgressBar } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockIceVolumeResult } from "@/lib/mock";
import { Database, Play, Snowflake, Percent, Layers, Beaker, Ruler } from "lucide-react";

export default function IceVolumePage() {
  const [ran, setRan] = useState(false);
  const result = useApi(api.analysis.iceVolume, mockIceVolumeResult, [ran]);

  const r = result.data ?? mockIceVolumeResult;

  return (
    <PageShell
      title="Ice Volume Estimation"
      subtitle="Rayleigh dielectric mixing model — subsurface ice volume within top 5 m of lunar regolith"
    >
      <MockNotice show={result.isMock} />

      <div className="mb-6 flex flex-wrap items-center gap-3">
        <button className="btn-primary" onClick={() => setRan((v) => !v)}>
          <Play className="h-4 w-4" /> Estimate Ice Volume
        </button>
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Ice Volume (5m depth)" value={(r.total_volume_m3 / 1000).toFixed(1)} unit="×10³ m³" icon={Database} tone="accent" />
        <StatCard label="Volume Fraction" value={r.volume_fraction_pct.toFixed(1)} unit="%" icon={Percent} tone="green" />
        <StatCard label="Ice-Positive Pixels" value={r.ice_pixels.toLocaleString()} icon={Snowflake} tone="violet" />
        <StatCard label="Mean Concentration" value={(r.mean_concentration * 100).toFixed(1)} unit="%" icon={Beaker} tone="amber" />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-3">
        <Card>
          <CardHeader title="Volume Breakdown" icon={Database} />
          <div className="card-pad space-y-5">
            <div>
              <div className="mb-1 flex items-center justify-between text-sm">
                <span className="text-slate-400">Total Ice Volume</span>
                <span className="font-mono text-slate-200">{r.total_volume_m3.toLocaleString()} m³</span>
              </div>
              <ProgressBar value={r.volume_fraction_pct} tone="accent" />
              <p className="mt-1 text-xs text-slate-500">{r.volume_fraction_pct}% of max possible volume</p>
            </div>
            <div>
              <div className="mb-1 flex items-center justify-between text-sm">
                <span className="text-slate-400">Max Possible Volume</span>
                <span className="font-mono text-slate-200">{r.max_possible_volume_m3.toLocaleString()} m³</span>
              </div>
              <ProgressBar value={100} tone="green" />
            </div>
          </div>
        </Card>

        <Card>
          <CardHeader title="Methodology" icon={Beaker} />
          <div className="card-pad space-y-3 text-sm">
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Model</p>
              <p className="text-slate-200">Rayleigh dielectric mixing</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Depth</p>
              <p className="text-slate-200">Top {r.depth_m} m of regolith</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Detection Criteria</p>
              <p className="text-slate-200">CPR &gt; 1.0 &amp; DOP &lt; 0.13</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Concentration</p>
              <p className="text-slate-200">70% ice probability + 30% CPR-based</p>
            </div>
          </div>
        </Card>

        <Card>
          <CardHeader title="Dielectric Properties" icon={Layers} />
          <div className="card-pad space-y-3 text-sm">
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Effective ε′ (real)</p>
              <p className="font-mono text-slate-200">{r.effective_permittivity_real}</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Effective ε″ (imag)</p>
              <p className="font-mono text-slate-200">{r.effective_permittivity_imag}</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Regolith ε</p>
              <p className="text-slate-200">3.2 + j0.01</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Pure Ice ε</p>
              <p className="text-slate-200">3.17 + j0.001</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
              <p className="text-xs text-slate-500">Resolution</p>
              <p className="text-slate-200">5 m/pixel (25 m² per pixel)</p>
            </div>
          </div>
        </Card>
      </section>
    </PageShell>
  );
}
