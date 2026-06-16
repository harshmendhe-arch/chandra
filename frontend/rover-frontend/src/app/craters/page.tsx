"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, MockNotice, Badge } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockCraterResult } from "@/lib/mock";
import { Milestone, Play, FileText, CheckCircle2, Hash, Map } from "lucide-react";

export default function CratersPage() {
  const [ran, setRan] = useState(false);
  const result = useApi(api.terrain.craters, mockCraterResult, [ran]);

  const r = result.data ?? mockCraterResult;

  return (
    <PageShell title="Crater Detection" subtitle="TMC-2 / OHRC crater morphology pipeline">
      <MockNotice show={result.isMock} />

      <div className="mb-6 flex flex-wrap items-center gap-3">
        <button
          className="btn-primary"
          onClick={() => setRan((v) => !v)}
        >
          <Play className="h-4 w-4" /> Detect Craters
        </button>
        {ran && <Badge value="executed" />}
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Craters Detected" value={r.crater_count} icon={Hash} tone="accent" />
        <StatCard label="Pipeline Status" value={r.status} icon={CheckCircle2} tone={r.status === "complete" ? "green" : "amber"} />
        <StatCard label="Report Path" value={r.report.split("/").pop() ?? ""} icon={FileText} tone="violet" />
        <StatCard label="Source" value="TMC-2 / OHRC" icon={Map} tone="green" />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-2">
        <Card>
          <CardHeader title="Detection Results" icon={Milestone} />
          <div className="card-pad">
            <div className="grid-bg aspect-[4/3] overflow-hidden rounded-lg border border-line bg-base-900">
              <div className="flex h-full items-center justify-center">
                <div className="rounded-lg bg-base-800/80 px-6 py-4 text-center">
                  <Milestone className="mx-auto mb-3 h-12 w-12 text-amber-400" />
                  <p className="text-3xl font-bold text-slate-100">{r.crater_count}</p>
                  <p className="text-sm text-slate-400">craters identified</p>
                </div>
              </div>
            </div>
          </div>
        </Card>
        <Card>
          <CardHeader title="Morphology Report" icon={FileText} />
          <div className="card-pad">
            <div className="grid-bg aspect-[4/3] overflow-hidden rounded-lg border border-line bg-base-900">
              <div className="flex h-full items-center justify-center">
                <div className="rounded-lg bg-base-800/80 px-6 py-4 text-center">
                  <FileText className="mx-auto mb-3 h-12 w-12 text-accent" />
                  <p className="text-sm text-slate-300">{r.report}</p>
                  <p className="mt-2 text-xs text-slate-500">Report saved to disk</p>
                </div>
              </div>
            </div>
          </div>
        </Card>
      </section>
    </PageShell>
  );
}
