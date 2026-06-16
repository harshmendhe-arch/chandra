import numpy as np
import rasterio
from pathlib import Path
from scipy.ndimage import zoom

BASE_DIR = Path(__file__).resolve().parent.parent
DEM_PATH = BASE_DIR / "data/raw/dem/LM7_final_adj_5mpp_surf.tif"
PSR_OUTPUT = BASE_DIR / "data/processed/psr_map.tif"
SHADOWED_CRATER_OUTPUT = BASE_DIR / "data/processed/doubly_shadowed_craters.tif"
CRATER_MAP_OUTPUT = BASE_DIR / "data/processed/craters.tif"

LUNAR_OBLIQUITY = 1.54
DS_FACTOR = 20


def horizon_scan_west(dem, xres):
    rows, cols = dem.shape
    h = np.full_like(dem, -90.0)
    for r in range(rows):
        m = -90.0
        for c in range(cols - 1, -1, -1):
            h[r, c] = m
            if c > 0:
                dh = dem[r, c - 1] - dem[r, c]
                a = np.degrees(np.arctan2(dh, xres))
                if a > m:
                    m = a
    return h


def horizon_scan_east(dem, xres):
    rows, cols = dem.shape
    h = np.full_like(dem, -90.0)
    for r in range(rows):
        m = -90.0
        for c in range(cols):
            h[r, c] = m
            if c < cols - 1:
                dh = dem[r, c + 1] - dem[r, c]
                a = np.degrees(np.arctan2(dh, xres))
                if a > m:
                    m = a
    return h


def horizon_scan_north(dem, yres):
    rows, cols = dem.shape
    h = np.full_like(dem, -90.0)
    for c in range(cols):
        m = -90.0
        for r in range(rows - 1, -1, -1):
            h[r, c] = m
            if r > 0:
                dh = dem[r - 1, c] - dem[r, c]
                a = np.degrees(np.arctan2(dh, yres))
                if a > m:
                    m = a
    return h


def horizon_scan_south(dem, yres):
    rows, cols = dem.shape
    h = np.full_like(dem, -90.0)
    for c in range(cols):
        m = -90.0
        for r in range(rows):
            h[r, c] = m
            if r < rows - 1:
                dh = dem[r + 1, c] - dem[r, c]
                a = np.degrees(np.arctan2(dh, yres))
                if a > m:
                    m = a
    return h


def horizon_scan_nw(dem, xres, yres):
    rows, cols = dem.shape
    diag = max(rows, cols)
    h = np.full_like(dem, -90.0)
    for start in range(-diag, diag):
        m = -90.0
        for k in range(diag):
            r = start + k
            c = k
            if 0 <= r < rows and 0 <= c < cols:
                h[r, c] = max(h[r, c], m)
                if r > 0 and c > 0:
                    dh = dem[r - 1, c - 1] - dem[r, c]
                    d = np.sqrt(xres**2 + yres**2)
                    a = np.degrees(np.arctan2(dh, d))
                    if a > m:
                        m = a
    return h


def horizon_scan_se(dem, xres, yres):
    rows, cols = dem.shape
    diag = max(rows, cols)
    h = np.full_like(dem, -90.0)
    for start in range(-diag, diag):
        m = -90.0
        for k in range(diag):
            r = start + k
            c = k
            if 0 <= r < rows and 0 <= c < cols:
                h[rows - 1 - r, c] = max(h[rows - 1 - r, c], m)
                rr = rows - 1 - r
                if rr > 0 and c > 0:
                    dh = dem[rr - 1, c - 1] - dem[rr, c]
                    d = np.sqrt(xres**2 + yres**2)
                    a = np.degrees(np.arctan2(dh, d))
                    if a > m:
                        m = a
    return h


def get_sky_horizon(dem, xres, yres):
    print("  Computing horizon in 4 cardinal directions...")
    h_w = horizon_scan_west(dem, xres)
    h_e = horizon_scan_east(dem, xres)
    h_n = horizon_scan_north(dem, yres)
    h_s = horizon_scan_south(dem, yres)
    horizon = np.maximum.reduce([h_w, h_e, h_n, h_s])

    print("  Computing horizon in 4 diagonal directions...")
    h_nw = horizon_scan_nw(dem, xres, yres)
    h_se = horizon_scan_se(dem, xres, yres)
    horizon = np.maximum(horizon, h_nw)
    horizon = np.maximum(horizon, h_se)
    return horizon


def compute_max_solar_elevation(lat):
    lat_r = np.radians(lat)
    max_dec = np.radians(LUNAR_OBLIQUITY)
    sin_max = np.sin(lat_r) * np.sin(max_dec) + np.cos(lat_r) * np.cos(max_dec)
    return np.degrees(np.arcsin(np.clip(sin_max, -1, 1)))


def compute_psr(dem_path, output_path):
    print("Loading DEM for PSR analysis...")
    with rasterio.open(dem_path) as src:
        dem = src.read(1).astype(np.float32)
        profile = src.profile
        transform = src.transform
        nodata = src.nodata

    if nodata is not None:
        dem = np.where(np.isnan(dem) | (dem == nodata), np.nan, dem)

    rows, cols = dem.shape
    xres = abs(transform.a)
    yres = abs(transform.e)
    print(f"DEM: {rows}x{cols}, {xres:.1f}m/px")

    center_y = transform.f + yres * rows / 2
    center_x = transform.c + xres * cols / 2
    dist_from_pole = np.sqrt(center_x**2 + center_y**2)
    lat = -90.0 + np.degrees(dist_from_pole / 1737400.0)
    max_solar_elev = compute_max_solar_elevation(lat)
    print(f"Max solar elevation at ~{lat:.2f}°: {max_solar_elev:.2f}°")

    ds_rows = (rows + DS_FACTOR - 1) // DS_FACTOR
    ds_cols = (cols + DS_FACTOR - 1) // DS_FACTOR
    valid_dem = dem[~np.isnan(dem)]
    fill_value = float(np.nanmin(valid_dem)) if valid_dem.size > 0 else 0.0

    dem_small = zoom(
        np.nan_to_num(dem, nan=fill_value),
        ds_rows / rows,
        order=1,
    )
    dem_small = dem_small[:ds_rows, :ds_cols]
    print(f"Downsampled to {ds_rows}x{ds_cols} for horizon computation")

    horizon_small = get_sky_horizon(dem_small, xres * DS_FACTOR, yres * DS_FACTOR)
    horizon = zoom(horizon_small, rows / ds_rows, order=0)[:rows, :cols]
    print("Horizon map computed")

    psr = ((horizon > max_solar_elev) & ~np.isnan(dem)).astype(np.uint8)

    profile.update(dtype=rasterio.uint8, nodata=255)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(psr, indexes=1)

    psr_count = int(np.sum(psr == 1))
    total_valid = int(np.sum(~np.isnan(dem)))
    print(f"PSR pixels: {psr_count} / {total_valid} ({100 * psr_count / max(total_valid, 1):.1f}%)")
    return output_path


def detect_craters_from_dem(dem_path, output_path):
    from scipy.ndimage import gaussian_filter, label

    print("Detecting craters from DEM...")

    with rasterio.open(dem_path) as src:
        dem = src.read(1).astype(np.float32)
        profile = src.profile
        nodata = src.nodata

    if nodata is not None:
        dem = np.where(
            np.isnan(dem) | (dem == nodata),
            np.nan,
            dem,
        )

    dem_smooth = gaussian_filter(
        np.nan_to_num(dem, nan=0.0),
        sigma=3,
    )

    grad_y = np.gradient(dem_smooth, axis=0)
    grad_x = np.gradient(dem_smooth, axis=1)

    grad_yy = np.gradient(grad_y, axis=0)
    grad_xx = np.gradient(grad_x, axis=1)

    curvature = grad_yy + grad_xx

    positive_mask = curvature > 0

    if np.any(positive_mask):
        positive_curvature = curvature[positive_mask]
        threshold = float(
            np.nanpercentile(
                positive_curvature,
                85,
            )
        )
    else:
        threshold = 0.0

    crater_mask = curvature > threshold

    crater_mask = (
        gaussian_filter(
            crater_mask.astype(np.float32),
            sigma=2,
        )
        > 0.3
    )

    labeled, _ = label(crater_mask)

    flat = labeled.astype(np.int64).ravel()

    counts = np.bincount(flat)

    valid = np.where(counts >= 20)[0]
    valid = valid[valid > 0]

    mapping = np.zeros(len(counts), dtype=np.uint16)

    for i, crater_id in enumerate(valid, start=1):
        mapping[int(crater_id)] = i

    crater_raster = (
        mapping[flat]
        .reshape(labeled.shape)
        .astype(np.uint16)
    )

    profile.update(
        dtype=rasterio.uint16,
        nodata=0,
    )

    output_path = Path(output_path)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with rasterio.open(
        output_path,
        "w",
        **profile,
    ) as dst:
        dst.write(crater_raster, indexes=1)

    n_craters = len(np.unique(crater_raster)) - 1

    print(f"Craters detected: {n_craters}")

    return output_path, crater_raster


def find_doubly_shadowed(psr_path, crater_raster, output_path):
    print("Identifying doubly shadowed craters...")
    with rasterio.open(psr_path) as src:
        psr = src.read(1)
        profile = src.profile

    doubly_shadowed = np.zeros_like(psr, dtype=np.uint8)
    if crater_raster is not None and np.any(crater_raster > 0):
        flat_psr = psr.astype(np.uint8).ravel()
        flat_cr = crater_raster.astype(np.int64).ravel()
        counts = np.bincount(flat_cr)
        shadowed_counts = np.bincount(
            flat_cr,
            weights=flat_psr.astype(np.float64),
        )
        valid = np.where((counts > 0) & (shadowed_counts > counts * 0.5))[0]
        for cid in valid:
            if cid == 0:
                continue
            mask = flat_cr == cid
            flat_psr_out = doubly_shadowed.ravel()
            flat_psr_out[mask & flat_psr.astype(bool)] = 1

    profile.update(dtype=rasterio.uint8, nodata=255)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(doubly_shadowed, indexes=1)
    count = int(np.sum(doubly_shadowed == 1))
    print(f"Doubly shadowed pixels: {count}")
    return output_path


if __name__ == "__main__":
    psr_path = compute_psr(DEM_PATH, PSR_OUTPUT)
    crater_path, crater_raster = detect_craters_from_dem(DEM_PATH, CRATER_MAP_OUTPUT)
    find_doubly_shadowed(psr_path, crater_raster, SHADOWED_CRATER_OUTPUT)
    print("PSR mapping complete.")
