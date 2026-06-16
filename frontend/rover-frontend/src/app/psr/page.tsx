"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, MockNotice, Badge } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockPsrResult, mockPsrStats } from "@/lib/mock";
import { Moon, Play, Map, Percent, Layers, CheckCircle2 } from "lucide-react";

export default function PsrPage() {
  const [ran, setRan] = useState(false);
  const result = useApi(api.terrain.psr, mockPsrResult, [ran]);
  const stats = useApi(api.terrain.psrStats, mockPsrStats, [ran]);

  const r = result.data ?? mockPsrResult;
  const s = stats.data ?? mockPsrStats;

  return (
    <PageShell title="PSR Pipeline" subtitle="Permanently Shadowed Region mapping & doubly-shadowed crater analysis">
      <MockNotice show={result.isMock} />

      <div className="mb-6 flex flex-wrap items-center gap-3">
        <button
          className="btn-primary"
          onClick={() => { setRan((v) => !v); }}
        >
          <Play className="h-4 w-4" /> Run PSR Pipeline
        </button>
        {ran && <Badge value="executed" />}
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Total Pixels" value={s.total_pixels.toLocaleString()} icon={Layers} tone="accent" />
        <StatCard label="PSR Pixels" value={s.psr_pixels.toLocaleString()} icon={Moon} tone="violet" />
        <StatCard label="PSR Coverage" value={s.psr_percentage.toFixed(1)} unit="%" icon={Percent} tone="green" />
        <StatCard label="Pipeline Status" value={r.status} icon={CheckCircle2} tone={r.status === "complete" ? "green" : "amber"} />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-3">
        <Card>
          <CardHeader title="PSR Map" icon={Map} />
          <div className="card-pad">
            <div className="grid-bg aspect-square overflow-hidden rounded-lg border border-line bg-base-900">
              <div className="flex h-full items-center justify-center">
                <div className="rounded-lg bg-base-800/80 px-4 py-3 text-center">
                  <Moon className="mx-auto mb-2 h-8 w-8 text-violet-400" />
                  <p className="text-xs text-slate-400">{r.psr_map}</p>
                </div>
              </div>
            </div>
          </div>
        </Card>
        <Card>
          <CardHeader title="Crater Map" icon={Layers} />
          <div className="card-pad">
            <div className="grid-bg aspect-square overflow-hidden rounded-lg border border-line bg-base-900">
              <div className="flex h-full items-center justify-center">
                <div className="rounded-lg bg-base-800/80 px-4 py-3 text-center">
                  <Layers className="mx-auto mb-2 h-8 w-8 text-amber-400" />
                  <p className="text-xs text-slate-400">{r.crater_map}</p>
                </div>
              </div>
            </div>
          </div>
        </Card>
        <Card>
          <CardHeader title="Doubly-Shadowed Map" icon={Moon} />
          <div className="card-pad">
            <div className="grid-bg aspect-square overflow-hidden rounded-lg border border-line bg-base-900">
              <div className="flex h-full items-center justify-center">
                <div className="rounded-lg bg-base-800/80 px-4 py-3 text-center">
                  <Moon className="mx-auto mb-2 h-8 w-8 text-accent" />
                  <p className="text-xs text-slate-400">{r.doubly_shadowed_map}</p>
                </div>
              </div>
            </div>
          </div>
        </Card>
      </section>
    </PageShell>
  );
}
