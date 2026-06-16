"use client";

import PageShell from "@/components/PageShell";
import { StatCard, Card, CardHeader, Badge, MockNotice, ProgressBar } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import {
  mockOverview,
  mockHazards,
  mockLandingSites,
  mockPsrStats,
  mockIceStats,
} from "@/lib/mock";
import {
  Snowflake,
  Moon,
  Radar,
  Mountain,
  Rocket,
  Route,
  AlertTriangle,
  Activity,
} from "lucide-react";

export default function DashboardPage() {
  const overview = useApi(api.overview, mockOverview, []);
  const hazards = useApi(() => api.terrain.hazards(), mockHazards, []);
  const sites = useApi(api.landing.list, mockLandingSites, []);

  const o = overview.data ?? mockOverview;

  return (
    <PageShell
      title="Lunar South Pole — Ice Explorer"
      subtitle="Detection & Characterization of Subsurface Ice using Chandrayaan-2 DFSAR & OHRC"
    >
      <MockNotice show={overview.isMock} />

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Rover Status" value={o.rover_status.toUpperCase()} icon={Activity} tone="green" delta={`Uptime ${o.uptime_hours} h`} />
        <StatCard label="Battery" value={o.battery} unit="%" icon={Activity} tone={o.battery > 40 ? "green" : "amber"} />
        <StatCard label="Ice Coverage" value={o.ice_coverage_pct} unit="%" icon={Snowflake} tone="accent" />
        <StatCard label="Active Alerts" value={o.active_alerts} icon={AlertTriangle} tone={o.active_alerts > 0 ? "red" : "green"} />
      </section>

      <section className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Hazards Detected" value={o.hazards_detected} icon={Mountain} tone="amber" />
        <StatCard label="Landing Candidates" value={o.landing_candidates} icon={Rocket} tone="violet" />
        <StatCard label="Distance Traveled" value={(o.distance_traveled_m / 1000).toFixed(2)} unit="km" icon={Route} tone="accent" />
        <StatCard label="PSR Coverage" value="36.1" unit="%" icon={Moon} tone="green" />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-3">
        <Card className="xl:col-span-2">
          <CardHeader
            title="Mission Overview — Problem Statement"
            icon={Radar}
          />
          <div className="card-pad space-y-3 text-sm text-slate-300">
            <p>
              <strong className="text-slate-100">Objective:</strong> Detection and
              characterization of subsurface ice in Lunar South Polar Regions using
              Chandrayaan-2 DFSAR and OHRC imagery for landing site and rover traverse
              planning.
            </p>
            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
                <p className="text-xs text-slate-500">Datasets</p>
                <p className="text-sm text-slate-200">DFSAR L-band · OHRC · TMC-2 · DEM 5m</p>
              </div>
              <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
                <p className="text-xs text-slate-500">Criteria</p>
                <p className="text-sm text-slate-200">CPR &gt; 1.0 &amp; DOP &lt; 0.13</p>
              </div>
              <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
                <p className="text-xs text-slate-500">Target</p>
                <p className="text-sm text-slate-200">Doubly-Shadowed Craters (Faustini PSR)</p>
              </div>
              <div className="rounded-lg border border-line bg-base-750 px-3 py-2.5">
                <p className="text-xs text-slate-500">Depth</p>
                <p className="text-sm text-slate-200">Top 5 m subsurface ice estimation</p>
              </div>
            </div>
          </div>
        </Card>

        <Card>
          <CardHeader title="Pipeline Status" icon={Activity} />
          <div className="space-y-3 p-5">
            <PipelineItem label="PSR Mapping" done={true} />
            <PipelineItem label="Doubly-Shadowed Craters" done={true} />
            <PipelineItem label="Crater Morphology (TMC-2/OHRC)" done={true} />
            <PipelineItem label="DFSAR CPR/DOP Computation" done={true} />
            <PipelineItem label="Ice Detection (CPR &gt; 1, DOP &lt; 0.13)" done={true} />
            <PipelineItem label="Ice Volume Estimation (5m)" done={true} />
            <PipelineItem label="Terrain Hazard + Ice Proximity" done={true} />
            <PipelineItem label="Solar-Constrained Path Planning" done={true} />
            <PipelineItem label="Landing Site Selection" done={true} />
          </div>
        </Card>
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-3">
        <Card>
          <CardHeader title="Recent Hazards" icon={AlertTriangle} />
          <div className="max-h-72 overflow-y-auto">
            {(hazards.data ?? mockHazards).slice(0, 8).map((h) => (
              <div key={h.id} className="flex items-center justify-between border-b border-line/60 px-5 py-3 last:border-0">
                <div>
                  <p className="text-sm font-medium text-slate-200">{h.id}</p>
                  <p className="text-xs capitalize text-slate-500">{h.type} · {h.size_m} m</p>
                </div>
                <Badge value={h.severity} />
              </div>
            ))}
          </div>
        </Card>

        <Card className="xl:col-span-2">
          <CardHeader title="Top Landing Candidates" icon={Rocket} />
          <div className="grid grid-cols-1 gap-4 p-5 sm:grid-cols-2 lg:grid-cols-3">
            {(sites.data ?? mockLandingSites)
              .slice().sort((a, b) => b.score - a.score).slice(0, 3)
              .map((s) => (
                <div key={s.id} className="rounded-lg border border-line bg-base-750 p-4">
                  <div className="flex items-center justify-between">
                    <p className="font-medium text-slate-100">{s.name}</p>
                    <Badge value={s.status} />
                  </div>
                  <p className="mt-1 font-mono text-xs text-slate-500">{s.lat.toFixed(2)}°, {s.lon.toFixed(2)}°</p>
                  <div className="mt-3 flex items-center justify-between text-xs text-slate-400">
                    <span>Suitability</span>
                    <span className="font-semibold text-slate-200">{s.score}/100</span>
                  </div>
                  <div className="mt-1.5">
                    <ProgressBar value={s.score} tone={s.score > 80 ? "green" : s.score > 65 ? "accent" : "amber"} />
                  </div>
                </div>
              ))}
          </div>
        </Card>
      </section>
    </PageShell>
  );
}

function PipelineItem({ label, done }: { label: string; done: boolean }) {
  return (
    <div className="flex items-center gap-2">
      <span className={`h-2 w-2 rounded-full ${done ? "bg-accent-green" : "bg-slate-600"}`} />
      <span className={`text-xs ${done ? "text-slate-300" : "text-slate-500"}`}>{label}</span>
    </div>
  );
}
