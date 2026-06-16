"use client";

import { useState } from "react";
import PageShell from "@/components/PageShell";
import { Card, CardHeader, StatCard, MockNotice, Badge, ProgressBar } from "@/components/ui";
import { useApi } from "@/lib/useApi";
import { api } from "@/lib/api";
import { mockIcePrediction } from "@/lib/mock";
import { Zap, Play, Brain, AlertTriangle, Thermometer } from "lucide-react";

export default function PredictPage() {
  const [ran, setRan] = useState(false);
  const prediction = useApi(
    () => api.predictIce(),
    mockIcePrediction,
    [ran]
  );

  const p = prediction.data ?? mockIcePrediction;

  const riskTone = p.risk === "HIGH" ? "red" : p.risk === "MEDIUM" ? "amber" : "green";

  return (
    <PageShell title="AI Ice Prediction" subtitle="XGBoost model — real-time subsurface ice probability inference">
      <MockNotice show={prediction.isMock} />

      <div className="mb-6 flex flex-wrap items-center gap-3">
        <button
          className="btn-primary"
          onClick={() => setRan((v) => !v)}
        >
          <Play className="h-4 w-4" /> Run Prediction
        </button>
        {ran && <Badge value="inferred" />}
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard
          label="Ice Probability"
          value={(p.ice_probability * 100).toFixed(0)}
          unit="%"
          icon={Brain}
          tone="accent"
        />
        <StatCard
          label="Risk Level"
          value={p.risk}
          icon={AlertTriangle}
          tone={riskTone}
        />
        <StatCard
          label="Model"
          value="XGBoost"
          icon={Zap}
          tone="violet"
        />
      </section>

      <section className="mt-6 grid grid-cols-1 gap-6 xl:grid-cols-2">
        <Card>
          <CardHeader title="Ice Probability Gauge" icon={Thermometer} />
          <div className="card-pad">
            <div className="flex flex-col items-center">
              <div className="relative mb-4 flex h-48 w-48 items-center justify-center">
                <svg className="h-full w-full -rotate-90" viewBox="0 0 120 120">
                  <circle cx="60" cy="60" r="54" fill="none" stroke="#1c2638" strokeWidth="8" />
                  <circle
                    cx="60" cy="60" r="54"
                    fill="none"
                    stroke={p.risk === "HIGH" ? "#f87171" : p.risk === "MEDIUM" ? "#fbbf24" : "#34d399"}
                    strokeWidth="8"
                    strokeDasharray={`${p.ice_probability * 339.292} 339.292`}
                    strokeLinecap="round"
                  />
                </svg>
                <span className="absolute text-4xl font-bold text-slate-100">
                  {(p.ice_probability * 100).toFixed(0)}%
                </span>
              </div>
              <ProgressBar value={p.ice_probability * 100} tone={riskTone} />
              <p className="mt-3 text-xs text-slate-500">
                AI model confidence interval: ±{(p.ice_probability * 0.12).toFixed(2)}
              </p>
            </div>
          </div>
        </Card>
        <Card>
          <CardHeader title="Inference Details" icon={Brain} />
          <div className="card-pad space-y-4">
            <div className="rounded-lg border border-line bg-base-750 px-4 py-3">
              <p className="text-xs text-slate-500">Model</p>
              <p className="text-sm text-slate-200">XGBoost Regressor v2.1</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-4 py-3">
              <p className="text-xs text-slate-500">Input Features</p>
              <p className="text-sm text-slate-200">CPR · DOP · Stokes Parameters · Local Slope · PSR Mask</p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-4 py-3">
              <p className="text-xs text-slate-500">Risk Threshold</p>
              <p className="flex items-center gap-2 text-sm text-slate-200">
                <Badge value="HIGH" /> &ge; 0.70
                <span className="ml-3"><Badge value="MEDIUM" /></span> 0.40 – 0.69
                <span className="ml-3"><Badge value="LOW" /></span> &lt; 0.40
              </p>
            </div>
            <div className="rounded-lg border border-line bg-base-750 px-4 py-3">
              <p className="text-xs text-slate-500">Prediction</p>
              <p className="text-sm text-slate-200">
                Ice probability: <span className="font-semibold text-accent">{(p.ice_probability * 100).toFixed(1)}%</span> —
                Risk: <span className={`font-semibold ${p.risk === "HIGH" ? "text-accent-red" : p.risk === "MEDIUM" ? "text-accent-amber" : "text-accent-green"}`}>{p.risk}</span>
              </p>
            </div>
          </div>
        </Card>
      </section>
    </PageShell>
  );
}
