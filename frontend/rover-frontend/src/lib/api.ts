/**
 * API client for the Chandrayaan-2 Lunar South Pole Ice Explorer backend.
 *
 * Backend route groups:
 *   - /api/terrain/*   (DEM, slope, hazards, PSR, craters)
 *   - /api/landing/*   (landing-site selection)
 *   - /api/radar/*     (DFSAR processing, ice detection, CPR/DOP)
 *   - /api/rover/*     (path planning, overview)
 *   - /api/analysis/*  (terrain-ice evaluation, ice volume estimation)
 */

const BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
    this.name = "ApiError";
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${BASE}${path}`;
  const res = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    cache: "no-store",
    ...options,
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || body.message || JSON.stringify(body);
    } catch { /* ignore */ }
    throw new ApiError(res.status, detail);
  }

  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) return (await res.json()) as T;
  return (await res.text()) as unknown as T;
}

const get = <T>(p: string) => request<T>(p);
const post = <T>(p: string, body?: unknown) =>
  request<T>(p, { method: "POST", body: body ? JSON.stringify(body) : undefined });

/* ----------------------------- Type models ----------------------------- */

export interface TerrainSummary {
  region: string;
  resolution_m: number;
  min_elevation: number;
  max_elevation: number;
  mean_slope: number;
  max_slope: number;
  hazard_cells: number;
  total_cells: number;
}

export interface SlopeStats {
  bins: { range: string; count: number }[];
  mean: number;
  max: number;
  safe_pct: number;
}

export interface HazardCell {
  id: string;
  lat: number;
  lon: number;
  type: "boulder" | "crater" | "slope" | "shadow";
  severity: "low" | "medium" | "high";
  size_m: number;
}

export interface LandingSite {
  id: string;
  name: string;
  lat: number;
  lon: number;
  score: number;
  slope: number;
  roughness: number;
  illumination: number;
  status: "candidate" | "approved" | "rejected";
}

export interface RadarScan {
  id: string;
  timestamp: string;
  band: string;
  cpr: number;
  dop: number;
  ice_probability: number;
  classification: "ice" | "rock" | "regolith" | "unknown";
}

export interface IceDetection {
  region: string;
  total_area_km2: number;
  ice_area_km2: number;
  ice_pct: number;
  confidence: number;
  cells: { lat: number; lon: number; ice_probability: number }[];
}

export interface PathPlan {
  id: string;
  start: [number, number];
  goal: [number, number];
  distance_m: number;
  estimated_time_min: number;
  max_slope: number;
  waypoints: [number, number][];
  safe: boolean;
}

export interface KpiOverview {
  rover_status: string;
  battery: number;
  distance_traveled_m: number;
  hazards_detected: number;
  landing_candidates: number;
  ice_coverage_pct: number;
  uptime_hours: number;
  active_alerts: number;
}

export interface PsrResult {
  psr_map: string;
  crater_map: string;
  doubly_shadowed_map: string;
  status: string;
}

export interface PsrStats {
  total_pixels: number;
  psr_pixels: number;
  psr_percentage: number;
}

export interface CraterResult {
  crater_count: number;
  report: string;
  status: string;
}

export interface IceDetectionResult {
  status: string;
  ice_map?: string;
  ice_probability_map?: string;
  cpr_map?: string;
  dop_map?: string;
}

export interface IceStats {
  ice_pixels: number;
  total_pixels: number;
  ice_percentage: number;
  mean_probability?: number;
  max_probability?: number;
}

export interface IcePrediction {
  ice_probability: number;
  risk: string;
}

export interface TerrainIceResult {
  score_map: string;
  report: string;
  status: string;
  safe_pixels?: number;
  moderate_pixels?: number;
  unsuitable_pixels?: number;
  mean_score?: number;
}

export interface IceVolumeResult {
  ice_pixels: number;
  mean_concentration: number;
  total_volume_m3: number;
  max_possible_volume_m3: number;
  volume_fraction_pct: number;
  effective_permittivity_real: number;
  effective_permittivity_imag: number;
  report: string;
  method: string;
  depth_m: number;
}

/* ------------------------------ Endpoints ------------------------------ */

export const api = {
  overview: () => get<KpiOverview>("/api/rover/overview"),

  terrain: {
    summary: (region = "default") =>
      get<TerrainSummary>(`/api/terrain/summary?region=${encodeURIComponent(region)}`),
    slope: (region = "default") =>
      get<SlopeStats>(`/api/terrain/slope?region=${encodeURIComponent(region)}`),
    hazards: (region = "default") =>
      get<HazardCell[]>(`/api/terrain/hazards?region=${encodeURIComponent(region)}`),
    demUrl: (region = "default") => `/api/terrain/dem?region=${encodeURIComponent(region)}`,
    slopeMapUrl: (region = "default") =>
      `/api/terrain/slope-map?region=${encodeURIComponent(region)}`,
    psr: () => post<PsrResult>("/api/terrain/psr"),
    psrStats: () => get<PsrStats>("/api/terrain/psr/stats"),
    craters: () => post<CraterResult>("/api/terrain/craters"),
  },

  landing: {
    list: () => get<LandingSite[]>("/api/landing/sites"),
    select: (payload: { region: string; max_slope?: number }) =>
      post<LandingSite[]>("/api/landing/select", payload),
    detail: (id: string) => get<LandingSite>(`/api/landing/sites/${id}`),
    approve: (id: string) => post<LandingSite>(`/api/landing/sites/${id}/approve`),
  },

  radar: {
    scans: () => get<RadarScan[]>("/api/radar/scans"),
    ice: (region = "default") =>
      get<IceDetection>(`/api/radar/ice?region=${encodeURIComponent(region)}`),
    process: (payload: { region: string }) =>
      post<IceDetection>("/api/radar/process", payload),
    metadata: () => get<Record<string, unknown>>("/api/radar/metadata"),
    iceDetection: () => post<IceDetectionResult>("/api/radar/ice-detection"),
    iceDetectionStats: () => get<IceStats>("/api/radar/ice-detection/stats"),
  },

  rover: {
    telemetry: () => get<Record<string, unknown>>("/api/rover/telemetry"),
    plans: () => get<PathPlan[]>("/api/rover/plans"),
    planPath: (payload: { start: [number, number]; goal: [number, number] }) =>
      post<PathPlan>("/api/rover/plan", payload),
  },

  analysis: {
    terrainIce: () => post<TerrainIceResult>("/api/analysis/terrain-ice"),
    iceVolume: () => post<IceVolumeResult>("/api/analysis/ice-volume"),
  },

  predictIce: () => post<IcePrediction>("/api/scada/predict/ice"),
};
