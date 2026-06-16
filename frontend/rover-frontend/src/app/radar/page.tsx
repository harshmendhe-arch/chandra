"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, Badge, MockNotice } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockRadarScans, mockIce } from "@/lib/mock";
import { Radar, Snowflake, Waves, Gauge, Play } from "lucide-react";
import {
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  ZAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";

export default function RadarPage() {
  const [region, setRegion] = useState("South Polar PSR");
  const scans = useApi(api.radar.scans, mockRadarScans, []);
  const ice = useApi(() => api.radar.ice(region), mockIce, [region]);

  const sc = scans.data ?? mockRadarScans;
  const ic = ice.data ?? mockIce;

  // CPR vs DOP scatter (ice signature analysis)
  const scatter = sc.map((s) => ({
    cpr: s.cpr,
    dop: s.dop,
    prob: s.ice_probability,
    cls: s.classification,
  }));

  return (
    <PageShell title="DFSAR Radar & Ice Detection" subtitle="Dual-Frequency SAR · CPR / DOP polarimetry & ice mapping">
      <MockNotice show={ice.isMock} />

      <div className="mb-6 flex flex-wrap items-center gap-3">
        <span className="text-sm text-slate-400">Survey region:</span>
        <input
          value={region}
          onChange={(e) => setRegion(e.target.value)}
          className="rounded-lg border border-line bg-base-800 px-3 py-2 text-sm text-slate-200 focus:border-accent/60 focus:outline-none"
        />
        <button className="btn-primary" onClick={() => ice.reload()}>
          <Play className="h-4 w-4" /> Process Scan
        </button>
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Ice Coverage" value={ic.ice_pct.toFixed(1)} unit="%" icon={Snowflake} tone="accent" />
        <StatCard label="Ice Area" value={ic.ice_area_km2.toFixed(0)} unit="km²" icon={Waves} tone="violet" />
        <StatCard label="Survey Area" value={ic.total_area_km2.toLocaleString()} unit="km²" icon={Radar} tone="green" />
        <StatCard label="Confidence" value={(ic.confidence * 100).toFixed(0)} unit="%" icon={Gauge} tone="amber" />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-2">
        {/* CPR vs DOP polarimetric scatter */}
        <Card>
          <CardHeader title="Polarimetric Signature (CPR vs DOP)" icon={Gauge} />
          <div className="card-pad h-80">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 10, bottom: 10, left: -10 }}>
                <CartesianGrid stroke="#1c2638" />
                <XAxis
                  type="number"
                  dataKey="cpr"
                  name="CPR"
                  stroke="#64748b"
                  fontSize={11}
                  label={{ value: "CPR", position: "insideBottom", offset: -2, fill: "#64748b", fontSize: 11 }}
                />
                <YAxis
                  type="number"
                  dataKey="dop"
                  name="DOP"
                  stroke="#64748b"
                  fontSize={11}
                  label={{ value: "DOP", angle: -90, position: "insideLeft", fill: "#64748b", fontSize: 11 }}
                />
                <ZAxis type="number" dataKey="prob" range={[60, 400]} />
                <Tooltip
                  cursor={{ strokeDasharray: "3 3" }}
                  contentStyle={{ background: "#0d1320", border: "1px solid #223049", borderRadius: 8 }}
                />
                <Scatter data={scatter}>
                  {scatter.map((p, i) => (
                    <Cell
                      key={i}
                      fill={p.cls === "ice" ? "#38bdf8" : p.cls === "rock" ? "#f87171" : p.cls === "regolith" ? "#fbbf24" : "#94a3b8"}
                    />
                  ))}
                </Scatter>
              </ScatterChart>
            </ResponsiveContainer>
            <div className="mt-2 flex flex-wrap gap-4 text-xs text-slate-400">
              <Legend color="#38bdf8" label="Ice" />
              <Legend color="#f87171" label="Rock" />
              <Legend color="#fbbf24" label="Regolith" />
              <Legend color="#94a3b8" label="Unknown" />
            </div>
          </div>
        </Card>

        {/* Ice probability map */}
        <Card>
          <CardHeader title="Ice Probability Map" icon={Snowflake} />
          <div className="card-pad">
            <div className="relative grid-bg aspect-square overflow-hidden rounded-lg border border-line bg-base-900">
              {/* radar sweep */}
              <div className="absolute left-1/2 top-1/2 h-px w-1/2 origin-left animate-sweep bg-gradient-to-r from-accent to-transparent" />
              {ic.cells.map((c, i) => (
                <span
                  key={i}
                  className="absolute h-1.5 w-1.5 rounded-full"
                  style={{
                    left: `${((c.lon + 180) / 360) * 100}%`,
                    top: `${((c.lat + 90) / 4 + 50) % 100}%`,
                    background: `rgba(56,189,248,${0.25 + c.ice_probability * 0.75})`,
                    boxShadow: c.ice_probability > 0.7 ? "0 0 6px rgba(56,189,248,0.8)" : "none",
                  }}
                />
              ))}
              <div className="absolute bottom-3 left-3 rounded-md bg-base-900/80 px-3 py-1.5 text-xs text-slate-300">
                {ic.region}
              </div>
            </div>
          </div>
        </Card>
      </section>

      {/* Scan log */}
      <section className="mt-6">
        <Card>
          <CardHeader title="DFSAR Scan Log" icon={Radar} />
          <div className="overflow-auto">
            <table className="w-full text-sm">
              <thead className="bg-base-800 text-left text-xs uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-5 py-3">Scan ID</th>
                  <th className="px-5 py-3">Timestamp</th>
                  <th className="px-5 py-3">Band</th>
                  <th className="px-5 py-3">CPR</th>
                  <th className="px-5 py-3">DOP</th>
                  <th className="px-5 py-3">Ice Prob.</th>
                  <th className="px-5 py-3">Class</th>
                </tr>
              </thead>
              <tbody>
                {sc.map((s) => (
                  <tr key={s.id} className="border-t border-line/60 hover:bg-base-750">
                    <td className="px-5 py-3 font-mono text-slate-300">{s.id}</td>
                    <td className="px-5 py-3 text-xs text-slate-400">
                      {new Date(s.timestamp).toLocaleString()}
                    </td>
                    <td className="px-5 py-3 text-slate-300">{s.band}</td>
                    <td className="px-5 py-3 text-slate-300">{s.cpr}</td>
                    <td className="px-5 py-3 text-slate-300">{s.dop}</td>
                    <td className="px-5 py-3 text-slate-300">{(s.ice_probability * 100).toFixed(0)}%</td>
                    <td className="px-5 py-3">
                      <Badge value={s.classification} />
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

function Legend({ color, label }: { color: string; label: string }) {
  return (
    <span className="flex items-center gap-1.5">
      <span className="h-2.5 w-2.5 rounded-full" style={{ background: color }} />
      {label}
    </span>
  );
}
