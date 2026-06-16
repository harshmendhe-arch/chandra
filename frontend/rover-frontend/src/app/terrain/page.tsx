"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, Badge, MockNotice, ProgressBar } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockTerrain, mockSlope, mockHazards } from "@/lib/mock";
import { Mountain, TrendingUp, Grid3x3, Layers, Play } from "lucide-react";
import {
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell,
} from "recharts";

const REGIONS = ["Shackleton Crater Rim", "Malapert Massif", "de Gerlache", "Haworth PSR"];

export default function TerrainPage() {
  const [region, setRegion] = useState(REGIONS[0]);
  const summary = useApi(() => api.terrain.summary(region), mockTerrain, [region]);
  const slope = useApi(() => api.terrain.slope(region), mockSlope, [region]);
  const hazards = useApi(() => api.terrain.hazards(region), mockHazards, [region]);

  const s = summary.data ?? mockTerrain;
  const sl = slope.data ?? mockSlope;
  const hz = hazards.data ?? mockHazards;

  const hazardCounts = hz.reduce<Record<string, number>>((acc, h) => {
    acc[h.type] = (acc[h.type] || 0) + 1;
    return acc;
  }, {});

  return (
    <PageShell title="Terrain Analysis" subtitle="Digital Elevation Model · slope & hazard mapping">
      <MockNotice show={summary.isMock} />

      <div className="mb-6 flex flex-wrap items-center gap-3">
        <span className="text-sm text-slate-400">Region:</span>
        <select
          value={region}
          onChange={(e) => setRegion(e.target.value)}
          className="rounded-lg border border-line bg-base-800 px-3 py-2 text-sm text-slate-200 focus:border-accent/60 focus:outline-none"
        >
          {REGIONS.map((r) => (
            <option key={r}>{r}</option>
          ))}
        </select>
        <button className="btn-primary" onClick={() => summary.reload()}>
          <Play className="h-4 w-4" /> Run Analysis
        </button>
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Mean Slope" value={s.mean_slope.toFixed(1)} unit="°" icon={TrendingUp} tone="accent" />
        <StatCard label="Max Slope" value={s.max_slope.toFixed(1)} unit="°" icon={TrendingUp} tone="amber" />
        <StatCard label="Elevation Range" value={`${s.min_elevation} → ${s.max_elevation}`} unit="m" icon={Layers} tone="violet" />
        <StatCard label="Hazard Cells" value={s.hazard_cells.toLocaleString()} icon={Mountain} tone="red" />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-3">
        {/* DEM visualization placeholder (served by backend /api/terrain/dem) */}
        <Card className="xl:col-span-2">
          <CardHeader
            title="Digital Elevation Model"
            icon={Grid3x3}
            action={<span className="text-xs text-slate-500">{s.resolution_m} m / px</span>}
          />
          <div className="card-pad">
            <div className="relative grid-bg aspect-[16/9] overflow-hidden rounded-lg border border-line bg-gradient-to-br from-base-700 via-base-800 to-base-900">
              {/* Simulated elevation heat overlay */}
              <div
                className="absolute inset-0 opacity-70 mix-blend-screen"
                style={{
                  background:
                    "radial-gradient(40% 50% at 30% 40%, rgba(167,139,250,0.55), transparent), radial-gradient(35% 45% at 70% 65%, rgba(56,189,248,0.5), transparent), radial-gradient(30% 30% at 55% 25%, rgba(248,113,113,0.4), transparent)",
                }}
              />
              <div className="absolute bottom-3 left-3 rounded-md bg-base-900/80 px-3 py-1.5 text-xs text-slate-300">
                {s.region}
              </div>
              <div className="absolute right-3 top-3 flex items-center gap-2 rounded-md bg-base-900/80 px-3 py-1.5 text-xs">
                <span className="h-2 w-2 rounded-full bg-violet-400" /> Low
                <span className="ml-2 h-2 w-2 rounded-full bg-accent" /> Mid
                <span className="ml-2 h-2 w-2 rounded-full bg-red-400" /> High
              </div>
            </div>
            <p className="mt-3 text-xs text-slate-500">
              Live DEM raster served from{" "}
              <code className="text-slate-400">/api/terrain/dem</code> when the backend is connected.
            </p>
          </div>
        </Card>

        {/* Slope distribution */}
        <Card>
          <CardHeader title="Slope Distribution" icon={TrendingUp} />
          <div className="card-pad">
            <div className="mb-4 flex items-center justify-between rounded-lg border border-line bg-base-750 px-4 py-3">
              <span className="text-sm text-slate-400">Traversable terrain</span>
              <span className="text-lg font-semibold text-accent-green">{sl.safe_pct}%</span>
            </div>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={sl.bins} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1c2638" />
                  <XAxis dataKey="range" stroke="#64748b" fontSize={10} tickLine={false} />
                  <YAxis stroke="#64748b" fontSize={10} tickLine={false} />
                  <Tooltip
                    contentStyle={{
                      background: "#0d1320",
                      border: "1px solid #223049",
                      borderRadius: 8,
                    }}
                  />
                  <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                    {sl.bins.map((b, i) => (
                      <Cell key={i} fill={i < 2 ? "#34d399" : i < 4 ? "#fbbf24" : "#f87171"} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </Card>
      </section>

      {/* Hazard breakdown + table */}
      <section className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader title="Hazard Composition" icon={Mountain} />
          <div className="card-pad space-y-4">
            {Object.entries(hazardCounts).map(([type, count]) => {
              const pct = Math.round((count / hz.length) * 100);
              return (
                <div key={type}>
                  <div className="mb-1 flex items-center justify-between text-sm">
                    <span className="capitalize text-slate-300">{type}</span>
                    <span className="text-slate-400">{count}</span>
                  </div>
                  <ProgressBar value={pct} tone={type === "crater" ? "red" : type === "boulder" ? "amber" : "accent"} />
                </div>
              );
            })}
          </div>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader title="Hazard Catalog" icon={Grid3x3} />
          <div className="max-h-80 overflow-auto">
            <table className="w-full text-sm">
              <thead className="sticky top-0 bg-base-800 text-left text-xs uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-5 py-3">ID</th>
                  <th className="px-5 py-3">Type</th>
                  <th className="px-5 py-3">Coordinates</th>
                  <th className="px-5 py-3">Size</th>
                  <th className="px-5 py-3">Severity</th>
                </tr>
              </thead>
              <tbody>
                {hz.map((h) => (
                  <tr key={h.id} className="border-t border-line/60 hover:bg-base-750">
                    <td className="px-5 py-3 font-mono text-slate-300">{h.id}</td>
                    <td className="px-5 py-3 capitalize text-slate-300">{h.type}</td>
                    <td className="px-5 py-3 font-mono text-xs text-slate-400">
                      {h.lat.toFixed(3)}, {h.lon.toFixed(3)}
                    </td>
                    <td className="px-5 py-3 text-slate-300">{h.size_m} m</td>
                    <td className="px-5 py-3">
                      <Badge value={h.severity} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </section>
    </PageShell>
  );
}
