"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, MockNotice, ProgressBar } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockIceDetectionResult, mockIceStats } from "@/lib/mock";
import { Telescope, Play, Snowflake, Percent, Thermometer, CheckCircle2, Map } from "lucide-react";

export default function IceDetectionPage() {
  const [ran, setRan] = useState(false);
  const result = useApi(api.radar.iceDetection, mockIceDetectionResult, [ran]);
  const stats = useApi(api.radar.iceDetectionStats, mockIceStats, [ran]);

  const r = result.data ?? mockIceDetectionResult;
  const s = stats.data ?? mockIceStats;

  return (
    <PageShell title="Ice Detection Pipeline" subtitle="DFSAR ice detection — full pipeline from CPR/DOP to probability map">
      <MockNotice show={result.isMock} />

      <div className="mb-6 flex flex-wrap items-center gap-3">
        <button
          className="btn-primary"
          onClick={() => setRan((v) => !v)}
        >
          <Play className="h-4 w-4" /> Run Ice Detection
        </button>
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Ice Pixels" value={s.ice_pixels.toLocaleString()} icon={Snowflake} tone="accent" />
        <StatCard label="Total Pixels" value={s.total_pixels.toLocaleString()} icon={Map} tone="violet" />
        <StatCard label="Ice Coverage" value={s.ice_percentage.toFixed(1)} unit="%" icon={Percent} tone="green" />
        <StatCard label="Pipeline Status" value={r.status} icon={CheckCircle2} tone={r.status === "complete" ? "green" : "amber"} />
      </section>

      {(s.mean_probability !== undefined) && (
        <section className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
          <Card>
            <CardHeader title="Mean Ice Probability" icon={Thermometer} />
            <div className="card-pad">
              <p className="text-3xl font-semibold text-slate-100">{((s.mean_probability ?? 0) * 100).toFixed(1)}%</p>
              <ProgressBar value={(s.mean_probability ?? 0) * 100} tone="accent" />
            </div>
          </Card>
          <Card>
            <CardHeader title="Max Ice Probability" icon={Thermometer} />
            <div className="card-pad">
              <p className="text-3xl font-semibold text-slate-100">{((s.max_probability ?? 0) * 100).toFixed(1)}%</p>
              <ProgressBar value={(s.max_probability ?? 0) * 100} tone="green" />
            </div>
          </Card>
        </section>
      )}

      {r.ice_map && (
        <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-2">
          <Card>
            <CardHeader title="Ice Map" icon={Snowflake} />
            <div className="card-pad">
              <div className="grid-bg aspect-square overflow-hidden rounded-lg border border-line bg-base-900">
                <div className="flex h-full items-center justify-center">
                  <div className="rounded-lg bg-base-800/80 px-4 py-3 text-center">
                    <Snowflake className="mx-auto mb-2 h-8 w-8 text-accent" />
                    <p className="text-xs text-slate-400">{r.ice_map}</p>
                  </div>
                </div>
              </div>
            </div>
          </Card>
          <Card>
            <CardHeader title="Ice Probability Map" icon={Percent} />
            <div className="card-pad">
              <div className="grid-bg aspect-square overflow-hidden rounded-lg border border-line bg-base-900">
                <div className="flex h-full items-center justify-center">
                  <div className="rounded-lg bg-base-800/80 px-4 py-3 text-center">
                    <Percent className="mx-auto mb-2 h-8 w-8 text-violet-400" />
                    <p className="text-xs text-slate-400">{r.ice_probability_map}</p>
                  </div>
                </div>
              </div>
            </div>
          </Card>
        </section>
      )}
    </PageShell>
  );
}
