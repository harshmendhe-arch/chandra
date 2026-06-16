"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, Badge, MockNotice } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockPlans } from "@/lib/mock";
import type { PathPlan } from "@/lib/api";
import { Route, Navigation, Clock, TrendingUp, MapPin, Play } from "lucide-react";

export default function RoverPage() {
  const { data, isMock, reload } = useApi(api.rover.plans, mockPlans, []);
  const plans = data ?? mockPlans;
  const [selected, setSelected] = useState<PathPlan | null>(null);
  const active = selected ?? plans[0];

  // normalize waypoints to the SVG viewbox
  const all = active?.waypoints ?? [];
  const lats = all.map((w) => w[0]);
  const lons = all.map((w) => w[1]);
  const minLat = Math.min(...lats), maxLat = Math.max(...lats);
  const minLon = Math.min(...lons), maxLon = Math.max(...lons);
  const nx = (lon: number) => 40 + ((lon - minLon) / (maxLon - minLon || 1)) * 320;
  const ny = (lat: number) => 240 - ((lat - minLat) / (maxLat - minLat || 1)) * 200;
  const pathD = all.map((w, i) => `${i ? "L" : "M"} ${nx(w[1])} ${ny(w[0])}`).join(" ");

  return (
    <PageShell title="Rover Path Planning" subtitle="Slope-aware traverse planning & navigation">
      <MockNotice show={isMock} />

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Planned Traverses" value={plans.length} icon={Route} tone="accent" />
        <StatCard
          label="Total Distance"
          value={(plans.reduce((a, p) => a + p.distance_m, 0) / 1000).toFixed(2)}
          unit="km"
          icon={Navigation}
          tone="violet"
        />
        <StatCard
          label="Est. Time"
          value={(plans.reduce((a, p) => a + p.estimated_time_min, 0) / 60).toFixed(1)}
          unit="h"
          icon={Clock}
          tone="green"
        />
        <StatCard
          label="Unsafe Segments"
          value={plans.filter((p) => !p.safe).length}
          icon={TrendingUp}
          tone="red"
        />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Map */}
        <Card className="lg:col-span-2">
          <CardHeader
            title="Traverse Map"
            icon={MapPin}
            action={
              <button className="btn-ghost !py-1.5 !text-xs" onClick={reload}>
                <Play className="h-3.5 w-3.5" /> Replan
              </button>
            }
          />
          <div className="card-pad">
            <div className="grid-bg overflow-hidden rounded-lg border border-line bg-base-900">
              <svg viewBox="0 0 400 280" className="h-auto w-full">
                {active && (
                  <>
                    <path
                      d={pathD}
                      fill="none"
                      stroke={active.safe ? "#34d399" : "#f87171"}
                      strokeWidth={2.5}
                      strokeDasharray="6 4"
                    />
                    {all.map((w, i) => (
                      <g key={i}>
                        <circle cx={nx(w[1])} cy={ny(w[0])} r={i === 0 || i === all.length - 1 ? 7 : 4}
                          fill={i === 0 ? "#38bdf8" : i === all.length - 1 ? "#fbbf24" : "#64748b"} />
                        {(i === 0 || i === all.length - 1) && (
                          <text x={nx(w[1]) + 10} y={ny(w[0]) + 4} fill="#94a3b8" fontSize="10">
                            {i === 0 ? "START" : "GOAL"}
                          </text>
                        )}
                      </g>
                    ))}
                  </>
                )}
              </svg>
            </div>
            {active && (
              <div className="mt-3 flex flex-wrap gap-4 text-xs text-slate-400">
                <span>Distance: <b className="text-slate-200">{active.distance_m} m</b></span>
                <span>ETA: <b className="text-slate-200">{active.estimated_time_min} min</b></span>
                <span>Max slope: <b className="text-slate-200">{active.max_slope}°</b></span>
                <span>Status: <Badge value={active.safe ? "nominal" : "warning"} /></span>
              </div>
            )}
          </div>
        </Card>

        {/* Plan list */}
        <Card>
          <CardHeader title="Traverse Plans" icon={Route} />
          <div className="divide-y divide-line/60">
            {plans.map((p) => (
              <button
                key={p.id}
                onClick={() => setSelected(p)}
                className={`w-full px-5 py-4 text-left transition-colors hover:bg-base-750 ${
                  active?.id === p.id ? "bg-base-750" : ""
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-sm text-slate-200">{p.id}</span>
                  <Badge value={p.safe ? "approved" : "warning"} />
                </div>
                <p className="mt-1 font-mono text-xs text-slate-500">
                  {p.start[0].toFixed(2)},{p.start[1].toFixed(2)} → {p.goal[0].toFixed(2)},{p.goal[1].toFixed(2)}
                </p>
                <p className="mt-1 text-xs text-slate-400">
                  {p.distance_m} m · {p.estimated_time_min} min · {p.waypoints.length} waypoints
                </p>
              </button>
            ))}
          </div>
        </Card>
      </section>
    </PageShell>
  );
}
