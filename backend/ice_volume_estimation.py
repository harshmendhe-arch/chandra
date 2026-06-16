import numpy as np
import rasterio
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ICE_MAP = BASE_DIR / "data/processed/ice_detection.tif"
ICE_PROB_MAP = BASE_DIR / "data/processed/ice_probability.tif"
SLOPE_MAP = BASE_DIR / "data/processed/slope_map.tif"
CPR_MAP = BASE_DIR / "data/processed/cpr_map.tif"
REPORT_PATH = BASE_DIR / "outputs/reports/ice_volume_report.txt"

EPSILON_R_REGOLITH = 3.2
EPSILON_I_REGOLITH = 0.01
EPSILON_R_ICE = 3.17
EPSILON_I_ICE = 0.001
EPSILON_R_VOID = 1.0
EPSILON_I_VOID = 0.0


def rayleigh_mixing_model(
    ice_volume_fraction,
    host_permittivity_real=EPSILON_R_REGOLITH,
    host_permittivity_imag=EPSILON_I_REGOLITH,
    inclusion_permittivity_real=EPSILON_R_ICE,
    inclusion_permittivity_imag=EPSILON_I_ICE,
):
    eps_host = host_permittivity_real + 1j * host_permittivity_imag
    eps_inc = inclusion_permittivity_real + 1j * inclusion_permittivity_imag
    f = ice_volume_fraction

    eps_eff = eps_host * (
        1 + 3 * f * (eps_inc - eps_host) / (eps_inc + 2 * eps_host + 1e-10)
    )
    return eps_eff.real.astype(np.float32), eps_eff.imag.astype(np.float32)


def ice_concentration_from_cpr(cpr):
    cpr_min, cpr_max = 0.5, 2.5
    concentration = np.clip((cpr - cpr_min) / (cpr_max - cpr_min), 0, 1)
    concentration = np.where(cpr < 0.8, 0.0, concentration)
    return concentration.astype(np.float32)


def ice_concentration_from_lst(
    ice_prob, cpr, dop
):
    prob_based = np.clip(ice_prob, 0, 1)
    cpr_based = ice_concentration_from_cpr(cpr)
    refined = 0.7 * prob_based + 0.3 * cpr_based
    refined = np.clip(refined, 0, 1)
    refined = np.where((cpr > 1.0) & (dop < 0.13), np.maximum(refined, 0.3), refined)
    return refined.astype(np.float32)


def estimate_ice_volume(
    concentration_map,
    pixel_area_m2,
    depth=5.0,
):
    total_conc = np.nansum(concentration_map.astype(np.float64))
    total_volume = total_conc * pixel_area_m2 * depth
    max_volume = np.sum(~np.isnan(concentration_map)) * pixel_area_m2 * depth
    return total_volume, max_volume


def run_volume_estimation():
    print("Estimating ice concentration and volume...")

    has_real_data = ICE_MAP.exists() and CPR_MAP.exists()
    width, height = 500, 500
    pixel_area_m2 = 25.0

    if has_real_data:
        with rasterio.open(ICE_MAP) as src:
            ice_mask = src.read(1).astype(np.float32)
            width = src.width
            height = src.height

        with rasterio.open(CPR_MAP) as src:
            cpr = src.read(1).astype(np.float32)

        dop_path = BASE_DIR / "data/processed/dop_map.tif"
        if dop_path.exists():
            with rasterio.open(dop_path) as src:
                dop = src.read(1).astype(np.float32)
        else:
            dop = np.full_like(cpr, 0.15, dtype=np.float32)

        ice_prob = ice_mask.copy()
        if ICE_PROB_MAP.exists():
            with rasterio.open(ICE_PROB_MAP) as src:
                ice_prob = src.read(1).astype(np.float32)

        concentration = ice_concentration_from_lst(ice_prob, cpr, dop)
    else:
        print("Real data not found. Running simulated estimation...")
        np.random.seed(42)
        cpr = np.random.exponential(0.8, (height, width)).astype(np.float32)
        dop = np.clip(
            np.random.normal(0.2, 0.08, (height, width)), 0.01, 0.5
        ).astype(np.float32)
        ice_prob = np.zeros_like(cpr, dtype=np.float32)
        ice_prob[(cpr > 1.0) & (dop < 0.13)] = np.random.uniform(0.6, 0.9, size=np.sum((cpr > 1.0) & (dop < 0.13)))
        concentration = ice_concentration_from_lst(ice_prob, cpr, dop)

    eps_r, eps_i = rayleigh_mixing_model(concentration)
    total_volume, max_volume = estimate_ice_volume(concentration, pixel_area_m2, depth=5.0)
    ice_pixels = int(np.sum(concentration > 0.05))
    mean_conc = float(np.nanmean(concentration[concentration > 0.01])) if np.any(concentration > 0.01) else 0.0

    print(f"\nIce Volume Estimation Results:")
    print(f"  Ice-positive pixels: {ice_pixels}")
    print(f"  Mean concentration: {mean_conc:.3f}")
    print(f"  Total ice volume (top 5m): {total_volume:.2f} m³")
    print(f"  Effective permittivity range: {np.nanmin(eps_r):.2f} - {np.nanmax(eps_r):.2f}")

    Path(REPORT_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write(
            f"""ICE VOLUME ESTIMATION REPORT
{'=' * 40}

Method: Radar backscatter + Rayleigh dielectric mixing model
Depth range: 0 - 5 m below surface

Results:
  Ice-positive pixels:     {ice_pixels}
  Mean ice concentration:  {mean_conc:.4f}
  Total ice volume (5m):   {total_volume:.2f} m³
  Maximum possible volume: {max_volume:.2f} m³
  Volume fraction:         {100 * total_volume / max(max_volume, 1):.2f}%

Dielectric Properties (at radar frequency):
  Regolith permittivity:   {EPSILON_R_REGOLITH:.2f} + j{EPSILON_I_REGOLITH}
  Pure ice permittivity:   {EPSILON_R_ICE:.2f} + j{EPSILON_I_ICE}
  Effective (mean):        {np.nanmean(eps_r):.2f} + j{np.nanmean(eps_i):.4f}

Assumptions:
  - Uniform mixing of ice grains in regolith (Rayleigh model)
  - Ice fraction derived from CPR > 1.0 & DOP < 0.13 criteria
  - Constant 5 m depth penetration
  - 5 m/pixel spatial resolution (25 m² per pixel)
"""
        )

    return {
        "ice_pixels": ice_pixels,
        "mean_concentration": round(mean_conc, 4),
        "total_volume_m3": round(total_volume, 2),
        "max_possible_volume_m3": round(max_volume, 2),
        "volume_fraction_pct": round(100 * total_volume / max(max_volume, 1), 2),
        "effective_permittivity_real": round(float(np.nanmean(eps_r)), 3),
        "effective_permittivity_imag": round(float(np.nanmean(eps_i)), 5),
        "report": str(REPORT_PATH),
    }


if __name__ == "__main__":
    result = run_volume_estimation()
    for k, v in result.items():
        print(f"  {k}: {v}")
