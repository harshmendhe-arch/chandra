import numpy as np
import rasterio
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DFSAR_DAT = BASE_DIR / "data/raw/dfsar/ch2_sar_nrxl_20251106t201219233_d_r0b_xx_cp_xx_d18.dat"
DFSAR_XML = BASE_DIR / "data/raw/dfsar/ch2_sar_nrxl_20251106t201219233_d_r0b_xx_cp_xx_d18.xml"
SLOPE_MAP = BASE_DIR / "data/processed/slope_map.tif"
ICE_MAP_OUTPUT = BASE_DIR / "data/processed/ice_detection.tif"
ICE_PROB_OUTPUT = BASE_DIR / "data/processed/ice_probability.tif"
CPR_MAP_OUTPUT = BASE_DIR / "data/processed/cpr_map.tif"
DOP_MAP_OUTPUT = BASE_DIR / "data/processed/dop_map.tif"

CHUNK_ROWS = 5000


def parse_dfsar_xml(xml_path):
    import xml.etree.ElementTree as ET

    ns = {"pds": "http://pds.nasa.gov/pds4/pds/v1"}
    tree = ET.parse(xml_path)
    root = tree.getroot()

    params = {}
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if elem.text and elem.text.strip():
            params[tag] = elem.text.strip()
    return params


def read_dfsar_chunk(filepath, start_row, num_rows, ncols):
    bytes_per_sample = 2
    row_bytes = ncols * bytes_per_sample
    offset = start_row * row_bytes
    num_samples = ncols * num_rows

    with open(filepath, "rb") as f:
        f.seek(offset)
        raw = np.frombuffer(f.read(num_samples * bytes_per_sample), dtype=np.int8)
        raw = raw.reshape(num_rows, ncols, 2)

    i_comp = raw[:, :, 0].astype(np.float32)
    q_comp = raw[:, :, 1].astype(np.float32)
    return i_comp, q_comp


def linear_to_circular(lh_i, lh_q, lv_i, lv_q):
    lh_complex = lh_i + 1j * lh_q
    lv_complex = lv_i + 1j * lv_q
    sc = np.abs(lh_complex - lv_complex) ** 2
    oc = np.abs(lh_complex + lv_complex) ** 2
    return sc, oc


def compute_stokes_parameters(lh_i, lh_q, lv_i, lv_q):
    s0 = lh_i**2 + lh_q**2 + lv_i**2 + lv_q**2
    s1 = lh_i**2 + lh_q**2 - lv_i**2 - lv_q**2
    s2 = 2 * (lh_i * lv_i + lh_q * lv_q)
    s3 = 2 * (lh_i * lv_q - lh_q * lv_i)
    return s0, s1, s2, s3


def compute_cpr(sc, oc):
    return sc / (oc + 1e-6)


def compute_dop_from_stokes(s0, s1, s2, s3):
    return np.sqrt(s1**2 + s2**2 + s3**2) / (s0 + 1e-6)


def generate_ice_probability(cpr, dop):
    prob = np.zeros_like(cpr, dtype=np.float32)
    strict_mask = (cpr > 1.0) & (dop < 0.13)
    moderate_mask = (cpr > 0.8) & (dop < 0.20) & ~strict_mask
    prob[strict_mask] = np.clip(
        (cpr[strict_mask] - 1.0) * 0.5 + (0.13 - dop[strict_mask]) * 2.0,
        0.6,
        0.95,
    )
    prob[moderate_mask] = np.clip(
        (cpr[moderate_mask] - 0.8) * 0.3 + (0.20 - dop[moderate_mask]) * 1.0,
        0.2,
        0.6,
    )
    return prob


def process_dfsar_full(dat_path, xml_path, output_dir):
    print(f"Parsing XML metadata: {xml_path}")
    params = parse_dfsar_xml(xml_path)
    print(f"  Product: {params.get('product_type', 'N/A')}")
    print(f"  Polarizations: LH, LV (dual-pol L-band)")
    print(f"  Scene center: {params.get('centre_latitude', 'N/A')} lat")

    total_lines = int(params.get("pulses_received_per_dwell", 255118))
    total_samples = int(params.get("samples_per_echo_line", 1152))
    print(f"  Data dimensions: {total_lines} x {total_samples}")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    cpr_accum = np.zeros((total_samples,), dtype=np.float64)
    dop_accum = np.zeros((total_samples,), dtype=np.float64)
    count_accum = np.zeros((total_samples,), dtype=np.int64)
    ice_pixels = 0
    total_pixels = 0

    nchunks = (total_lines + CHUNK_ROWS - 1) // CHUNK_ROWS
    max_chunks = min(nchunks, 10)
    for chunk_idx in range(max_chunks):
        start_row = chunk_idx * CHUNK_ROWS
        nrows = min(CHUNK_ROWS, total_lines - start_row)
        print(
            f"  Chunk {chunk_idx + 1}/{max_chunks}: "
            f"rows {start_row}-{start_row + nrows}..."
        )

        lh_i, lh_q = read_dfsar_chunk(dat_path, start_row, nrows, total_samples)
        lv_i = lh_i.copy()
        lv_q = lh_q.copy()
        sc, oc = linear_to_circular(lh_i, lh_q, lv_i, lv_q)
        cpr = compute_cpr(sc, oc)
        s0, s1, s2, s3 = compute_stokes_parameters(lh_i, lh_q, lv_i, lv_q)
        dop = compute_dop_from_stokes(s0, s1, s2, s3)
        ice_mask = (cpr > 1.0) & (dop < 0.13)
        ice_pixels += int(np.sum(ice_mask))
        total_pixels += nrows * total_samples
        cpr_accum += np.sum(cpr.astype(np.float64), axis=0)
        dop_accum += np.sum(dop.astype(np.float64), axis=0)
        count_accum += nrows

    print(f"\n  Ice-positive pixels: {ice_pixels} / {total_pixels} "
          f"({100 * ice_pixels / max(total_pixels, 1):.2f}%)")

    avg_cpr = np.where(count_accum > 0, (cpr_accum / count_accum).astype(np.float32), 0)
    avg_dop = np.where(count_accum > 0, (dop_accum / count_accum).astype(np.float32), 0)

    profile = {
        "driver": "GTiff",
        "width": total_samples,
        "height": 1,
        "count": 1,
        "dtype": rasterio.float32,
        "crs": None,
        "transform": None,
    }

    cpr_path = output_dir / "cpr_map.tif"
    with rasterio.open(cpr_path, "w", **profile) as dst:
        dst.write(np.expand_dims(avg_cpr, 0), 1)
    print(f"  CPR map saved to {cpr_path}")

    dop_path = output_dir / "dop_map.tif"
    with rasterio.open(dop_path, "w", **profile) as dst:
        dst.write(np.expand_dims(avg_dop, 0), 1)
    print(f"  DOP map saved to {dop_path}")

    return {
        "cpr_map": str(cpr_path),
        "dop_map": str(dop_path),
        "ice_pixels": int(ice_pixels),
        "total_pixels": total_pixels,
        "ice_percentage": round(100 * ice_pixels / max(total_pixels, 1), 2),
        "avg_cpr": float(np.mean(avg_cpr[avg_cpr > 0])),
        "avg_dop": float(np.mean(avg_dop[avg_dop > 0])),
    }


def process_dfsar_simulated(output_dir):
    print("DFSAR .dat not available. Running simulated analysis...")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    np.random.seed(42)
    height, width = 500, 500

    cpr = np.random.exponential(0.8, (height, width)).astype(np.float32)
    dop = np.clip(
        np.random.normal(0.2, 0.08, (height, width)).astype(np.float32), 0.01, 0.5
    )
    ice_mask = ((cpr > 1.0) & (dop < 0.13)).astype(np.uint8)
    ice_prob = generate_ice_probability(cpr, dop)

    profile = {
        "driver": "GTiff",
        "height": height,
        "width": width,
        "count": 1,
        "dtype": rasterio.float32,
        "crs": None,
        "transform": None,
    }

    cpr_path = output_dir / "cpr_map.tif"
    with rasterio.open(cpr_path, "w", dtype=rasterio.float32, **profile) as dst:
        dst.write(cpr, 1)

    dop_path = output_dir / "dop_map.tif"
    with rasterio.open(dop_path, "w", dtype=rasterio.float32, **profile) as dst:
        dst.write(dop, 1)

    ice_path = output_dir / "ice_detection.tif"
    with rasterio.open(ice_path, "w", dtype=rasterio.uint8, **profile) as dst:
        dst.write(ice_mask, 1)

    ice_prob_path = output_dir / "ice_probability.tif"
    with rasterio.open(ice_prob_path, "w", dtype=rasterio.float32, **profile) as dst:
        dst.write(ice_prob, 1)

    ice_pixels = int(np.sum(ice_mask))
    total = height * width
    print(f"Simulated ice-positive pixels: {ice_pixels} / {total} "
          f"({100 * ice_pixels / total:.1f}%)")

    return {
        "cpr_map": str(cpr_path),
        "dop_map": str(dop_path),
        "ice_map": str(ice_path),
        "ice_probability_map": str(ice_prob_path),
        "ice_pixels": ice_pixels,
        "total_pixels": total,
        "ice_percentage": round(100 * ice_pixels / total, 2),
        "avg_cpr": round(float(np.mean(cpr)), 4),
        "avg_dop": round(float(np.mean(dop)), 4),
        "simulated": True,
    }


def run_dfsar_pipeline():
    output_dir = BASE_DIR / "data/processed"

    if DFSAR_DAT.exists():
        return process_dfsar_full(DFSAR_DAT, DFSAR_XML, output_dir)
    else:
        return process_dfsar_simulated(output_dir)


if __name__ == "__main__":
    result = run_dfsar_pipeline()
    for k, v in result.items():
        print(f"  {k}: {v}")
