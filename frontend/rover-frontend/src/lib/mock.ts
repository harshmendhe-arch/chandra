import type {
  KpiOverview,
  TerrainSummary,
  SlopeStats,
  HazardCell,
  LandingSite,
  RadarScan,
  IceDetection,
  PathPlan,
  PsrResult,
  PsrStats,
  CraterResult,
  IceDetectionResult,
  IceStats,
  IcePrediction,
  TerrainIceResult,
  IceVolumeResult,
} from "./api";

function seeded(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const T0 = 1717200000000;

export const mockOverview: KpiOverview = {
  rover_status: "nominal",
  battery: 82,
  distance_traveled_m: 14230,
  hazards_detected: 37,
  landing_candidates: 6,
  ice_coverage_pct: 18.4,
  uptime_hours: 412,
  active_alerts: 2,
};

export const mockTerrain: TerrainSummary = {
  region: "Shackleton Crater Rim",
  resolution_m: 5,
  min_elevation: -1240,
  max_elevation: 318,
  mean_slope: 7.2,
  max_slope: 41.6,
  hazard_cells: 1843,
  total_cells: 262144,
};

export const mockSlope: SlopeStats = {
  bins: [
    { range: "0-5°", count: 142000 },
    { range: "5-10°", count: 78000 },
    { range: "10-15°", count: 26000 },
    { range: "15-20°", count: 9800 },
    { range: "20-30°", count: 4400 },
    { range: "30°+", count: 1944 },
  ],
  mean: 7.2,
  max: 41.6,
  safe_pct: 84.1,
};

const HZTYPES: HazardCell["type"][] = ["boulder", "crater", "slope", "shadow"];
const SEV: HazardCell["severity"][] = ["low", "medium", "high"];
const hzRand = seeded(1337);
export const mockHazards: HazardCell[] = Array.from({ length: 24 }).map((_, i) => ({
  id: `HZ-${String(i + 1).padStart(3, "0")}`,
  lat: +(-89.4 + hzRand() * 0.8).toFixed(3),
  lon: +(-130 + hzRand() * 60).toFixed(3),
  type: HZTYPES[i % HZTYPES.length],
  severity: SEV[i % SEV.length],
  size_m: +(0.5 + hzRand() * 6).toFixed(1),
}));

export const mockLandingSites: LandingSite[] = [
  { id: "LS-01", name: "Malapert Plateau", lat: -86.0, lon: -2.9, score: 92, slope: 3.1, roughness: 0.18, illumination: 86, status: "approved" },
  { id: "LS-02", name: "Connecting Ridge", lat: -89.4, lon: -136.0, score: 88, slope: 4.5, roughness: 0.22, illumination: 81, status: "candidate" },
  { id: "LS-03", name: "de Gerlache Rim", lat: -88.5, lon: -68.7, score: 79, slope: 6.2, roughness: 0.31, illumination: 72, status: "candidate" },
  { id: "LS-04", name: "Shackleton Floor", lat: -89.9, lon: 0.0, score: 64, slope: 9.8, roughness: 0.44, illumination: 12, status: "rejected" },
  { id: "LS-05", name: "Haworth Crater", lat: -87.5, lon: -5.2, score: 71, slope: 7.0, roughness: 0.36, illumination: 38, status: "candidate" },
  { id: "LS-06", name: "Faustini Edge", lat: -87.3, lon: 84.9, score: 58, slope: 11.2, roughness: 0.51, illumination: 9, status: "rejected" },
];

const CLS: RadarScan["classification"][] = ["ice", "rock", "regolith", "unknown"];
const scRand = seeded(4242);
export const mockRadarScans: RadarScan[] = Array.from({ length: 12 }).map((_, i) => ({
  id: `SC-${String(i + 1).padStart(3, "0")}`,
  timestamp: new Date(T0 - i * 3600_000).toISOString(),
  band: "S-band",
  cpr: +(0.2 + scRand() * 1.1).toFixed(2),
  dop: +(0.1 + scRand() * 0.8).toFixed(2),
  ice_probability: +scRand().toFixed(2),
  classification: CLS[i % CLS.length],
}));

const iceRand = seeded(909);
export const mockIce: IceDetection = {
  region: "South Polar PSR",
  total_area_km2: 1820,
  ice_area_km2: 335,
  ice_pct: 18.4,
  confidence: 0.78,
  cells: Array.from({ length: 60 }).map(() => ({
    lat: +(-89 + iceRand() * 2).toFixed(3),
    lon: +(-180 + iceRand() * 360).toFixed(3),
    ice_probability: +iceRand().toFixed(2),
  })),
};

export const mockPlans: PathPlan[] = [
  {
    id: "PP-01",
    start: [-89.42, -135.6],
    goal: [-89.39, -134.9],
    distance_m: 1840,
    estimated_time_min: 386,
    max_slope: 12.4,
    safe: true,
    waypoints: [[-89.42, -135.6], [-89.415, -135.4], [-89.41, -135.2], [-89.40, -135.0], [-89.39, -134.9]],
  },
  {
    id: "PP-02",
    start: [-89.39, -134.9],
    goal: [-89.36, -134.2],
    distance_m: 2210,
    estimated_time_min: 462,
    max_slope: 18.9,
    safe: false,
    waypoints: [[-89.39, -134.9], [-89.385, -134.7], [-89.375, -134.5], [-89.36, -134.2]],
  },
];

export const mockPsrResult: PsrResult = {
  psr_map: "/static/maps/psr_map.tif",
  crater_map: "/static/maps/crater_map.tif",
  doubly_shadowed_map: "/static/maps/doubly_shadowed.tif",
  status: "complete",
};

export const mockPsrStats: PsrStats = {
  total_pixels: 262144,
  psr_pixels: 94671,
  psr_percentage: 36.12,
};

export const mockCraterResult: CraterResult = {
  crater_count: 147,
  report: "/static/reports/crater_morphology.txt",
  status: "complete",
};

export const mockIceDetectionResult: IceDetectionResult = {
  status: "complete",
  ice_map: "/static/maps/ice_map.tif",
  ice_probability_map: "/static/maps/ice_probability.tif",
};

export const mockIceStats: IceStats = {
  ice_pixels: 48321,
  total_pixels: 262144,
  ice_percentage: 18.43,
  mean_probability: 0.6721,
  max_probability: 0.9842,
};

export const mockIcePrediction: IcePrediction = {
  ice_probability: 0.82,
  risk: "HIGH",
};

export const mockTerrainIceResult: TerrainIceResult = {
  score_map: "data/processed/terrain_ice_score.tif",
  report: "outputs/reports/terrain_ice_evaluation.txt",
  status: "complete",
  safe_pixels: 142500,
  moderate_pixels: 78500,
  unsuitable_pixels: 41144,
  mean_score: 0.62,
};

export const mockIceVolumeResult: IceVolumeResult = {
  ice_pixels: 48321,
  mean_concentration: 0.324,
  total_volume_m3: 391400.25,
  max_possible_volume_m3: 3276800.0,
  volume_fraction_pct: 11.94,
  effective_permittivity_real: 3.185,
  effective_permittivity_imag: 0.0072,
  report: "outputs/reports/ice_volume_report.txt",
  method: "Rayleigh dielectric mixing model + CPR/DOP refined criteria",
  depth_m: 5.0,
};
