import geopandas as gpd
import rasterio
import numpy as np
import pandas as pd
import logging

from pathlib import Path
from glob import glob

PROJECT_DIR = Path(__file__).resolve().parent

# ==========================================
# 1. SET PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

PROJECT_DIR = BASE_DIR.parents[1]

RAW_DIR = PROJECT_DIR / "data" / "raw"

VECTOR_DIR = RAW_DIR / "vectors"

LANDSAT_DIR = RAW_DIR / "landsat"

PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

REPROJECTED_DIR = PROCESSED_DIR / "reprojected"

NDVI_DIR = PROCESSED_DIR / "ndvi"

SUMMARY_FILE = BASE_DIR / "my_batch_summary.csv"

TARGET_CRS = "EPSG:32631"


# ==========================================
# 2. CREATE OUTPUT FOLDERS
# ==========================================

for folder in [PROCESSED_DIR, REPROJECTED_DIR, NDVI_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


# ==========================================
# 3. SET UP LOGGING
# ==========================================

logging.basicConfig(
    filename=BASE_DIR / "my_batch_run.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


summary = []


# ==========================================
# 4. REPROJECT VECTOR LAYERS
# ==========================================

def reproject_vector(input_file):

    try:
        gdf = gpd.read_file(input_file)

        if gdf.crs is None:
            raise ValueError("Input layer has no CRS")

        reprojected = gdf.to_crs(TARGET_CRS)

        output_file = REPROJECTED_DIR / (
            Path(input_file).stem + ".gpkg"
        )

        reprojected.to_file(
            output_file,
            driver="GPKG"
        )

        logging.info(f"Reprojected successfully: {input_file}")

        summary.append({
            "file": str(input_file),
            "operation": "Reprojection",
            "status": "Success",
            "output": str(output_file)
        })

    except Exception as e:

        logging.error(f"Failed to reproject {input_file}: {e}")

        summary.append({
            "file": str(input_file),
            "operation": "Reprojection",
            "status": "Failed",
            "output": str(e)
        })


# ==========================================
# 5. PROCESS ALL VECTOR FILES
# ==========================================

def process_vectors():

    vector_files = sorted(glob(str(VECTOR_DIR / "*.gpkg")))

    for file in vector_files:
        reproject_vector(file)


# ==========================================
# 6. CALCULATE NDVI
# ==========================================

def calculate_ndvi(band4_file, band5_file):

    try:
        with rasterio.open(band4_file) as red:
            red_band = red.read(1).astype("float32")
            profile = red.profile.copy()
            red_nodata = red.nodata

        with rasterio.open(band5_file) as nir:
            nir_band = nir.read(1).astype("float32")
            nir_nodata = nir.nodata

            if nir.shape != red.shape:
                raise ValueError("Band dimensions do not match")

            if nir.transform != profile["transform"]:
                raise ValueError("Band transforms do not match")

            if nir.crs != profile["crs"]:
                raise ValueError("Band CRS does not match")

        denominator = nir_band + red_band

        valid = np.isfinite(nir_band) & np.isfinite(red_band)

        if red_nodata is not None:
            valid &= red_band != red_nodata

        if nir_nodata is not None:
            valid &= nir_band != nir_nodata

        valid &= denominator != 0

        ndvi = np.full(red_band.shape, -9999, dtype="float32")

        ndvi[valid] = (
            nir_band[valid] - red_band[valid]
        ) / denominator[valid]

        output_file = NDVI_DIR / (
            Path(band4_file).parent.name + "_NDVI.tif"
        )

        profile.update(
            dtype="float32",
            count=1,
            nodata=-9999,
            compress="lzw"
        )

        with rasterio.open(output_file, "w", **profile) as dst:
            dst.write(ndvi, 1)

        logging.info(f"NDVI calculated: {output_file}")

        summary.append({
            "file": str(band4_file),
            "operation": "NDVI",
            "status": "Success",
            "output": str(output_file)
        })

    except Exception as e:

        logging.error(f"NDVI failed for {band4_file}: {e}")

        summary.append({
            "file": str(band4_file),
            "operation": "NDVI",
            "status": "Failed",
            "output": str(e)
        })


# ==========================================
# 7. PROCESS ALL LANDSAT SCENES
# ==========================================

def process_landsat():

    band4_files = sorted(glob(
        str(LANDSAT_DIR / "*" / "*B4.tif")
    ))

    for band4 in band4_files:

        band5 = Path(band4).with_name(
            Path(band4).name.replace("B4", "B5")
        )

        if band5.exists():
            calculate_ndvi(band4, band5)

        else:
            logging.error(f"Missing Band 5 for {band4}")

            summary.append({
                "file": str(band4),
                "operation": "NDVI",
                "status": "Failed",
                "output": "Band 5 missing"
            })


# ==========================================
# 8. COUNT HEALTH FACILITIES PER WARD
# ==========================================

def count_facilities():

    import subprocess
    import sys

    grid_script = PROJECT_DIR / "month-03" / "week-11" / "my_count.py"

    try:

        if not grid_script.exists():
            raise FileNotFoundError(
                f"Grid script not found: {grid_script}"
            )

        result = subprocess.run(
            [sys.executable, str(grid_script)],
            capture_output=True,
            text=True,
            cwd=str(PROJECT_DIR)
        )

        print("GRID SCRIPT OUTPUT:")
        print(result.stdout)

        if result.returncode != 0:

            print("GRID SCRIPT ERROR:")
            print(result.stderr)

            raise RuntimeError(
                f"Grid script failed with exit code {result.returncode}"
            )

        logging.info("Health facility counting completed")

        summary.append({
            "file": str(grid_script),
            "operation": "Facility Count",
            "status": "Success",
            "output": result.stdout.strip()
        })

        return True

    except Exception as e:

        logging.error(f"Facility counting failed: {e}")

        summary.append({
            "file": str(grid_script),
            "operation": "Facility Count",
            "status": "Failed",
            "output": str(e)
        })

        return False

# ==========================================
# 9. SAVE SUMMARY CSV
# ==========================================

def save_summary():

    try:

        df = pd.DataFrame(summary)

        df.to_csv(SUMMARY_FILE, index=False)

        logging.info("Summary CSV saved successfully")

    except Exception as e:

        logging.error(f"Failed to save summary: {e}")
        print(f"Summary saving failed: {e}")


# ==========================================
# 10. MAIN FUNCTION
# ==========================================

def main():

    logging.info("Batch processing started")

    print("Starting batch processing...")

    process_vectors()

    print("Vector reprojection completed.")

    process_landsat()

    print("NDVI processing completed.")

    facility_status = count_facilities()

    if facility_status:
        print("Health facility counting completed.")
    else:
        print("Health facility counting failed.")
    save_summary()

    print("Summary CSV saved.")

    logging.info("Batch processing completed")

    print("Batch processing finished!")


# ==========================================
# 11. RUN SCRIPT
# ==========================================

if __name__ == "__main__":
    main()