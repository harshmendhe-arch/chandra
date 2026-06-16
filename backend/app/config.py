from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUTS_DIR = BASE_DIR / "outputs"

RAW_DEM = RAW_DIR / "dem/LM7_final_adj_5mpp_surf.tif"
RAW_SLOPE = RAW_DIR / "dem/LM7_final_adj_5mpp_slp.tif"
RAW_DEM_ERROR = RAW_DIR / "dem/LM7_final_adj_5mpp_toterr.tif"

DFSAR_DIR = RAW_DIR / "dfsar"

SLOPE_MAP = PROCESSED_DIR / "slope_map.tif"
HAZARD_MAP = PROCESSED_DIR / "hazard_map.tif"
LANDING_MAP = PROCESSED_DIR / "landing_map.tif"

PSR_MAP = PROCESSED_DIR / "psr_map.tif"
DOUBLY_SHADOWED_MAP = PROCESSED_DIR / "doubly_shadowed_craters.tif"
CRATER_MAP = PROCESSED_DIR / "craters.tif"
ICE_MAP = PROCESSED_DIR / "ice_detection.tif"
ICE_PROBABILITY_MAP = PROCESSED_DIR / "ice_probability.tif"
TERRAIN_ICE_SCORE = PROCESSED_DIR / "terrain_ice_score.tif"
SOLAR_ACCESS_MAP = PROCESSED_DIR / "solar_access.tif"
OPTIMAL_PATH = OUTPUTS_DIR / "rover_paths/optimal_path.geojson"

TMC2_ORTHO = RAW_DIR / "tmc2/ch2_tmc_ndn_20250430T1953404961_d_oth_d18/data/derived/20250430/ch2_tmc_ndn_20250430T1953404961_d_oth_d18.tif"
DFSAR_DAT = DFSAR_DIR / "ch2_sar_nrxl_20251106t201219233_d_r0b_xx_cp_xx_d18.dat"
DFSAR_XML = DFSAR_DIR / "ch2_sar_nrxl_20251106t201219233_d_r0b_xx_cp_xx_d18.xml"
DFSAR_OAT_CSV = DFSAR_DIR / "ch2_sar_nrxl_20251106t201219233_g_oat_xx_cp_xx_d18.csv"

CPR_MAP_OUTPUT = PROCESSED_DIR / "cpr_map.tif"
DOP_MAP_OUTPUT = PROCESSED_DIR / "dop_map.tif"

REPORTS_DIR = OUTPUTS_DIR / "reports"
TERRAIN_REPORT = REPORTS_DIR / "terrain_report.txt"
MORPHOLOGY_OUTPUT = REPORTS_DIR / "crater_morphology_report.txt"
TERRAIN_ICE_REPORT = REPORTS_DIR / "terrain_ice_evaluation.txt"
ICE_VOLUME_REPORT = REPORTS_DIR / "ice_volume_report.txt"