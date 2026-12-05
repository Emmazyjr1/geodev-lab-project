"""Month 3 pipeline: from raw data to an analysis-ready road & facility dataset.

Run from the root of your repository:
    uv run month-03/week-14/my_pipeline.py
"""

import logging
import time
from pathlib import Path

import matplotlib.pyplot as plt

import road_tools as rt

# ------------- settings: the only part you edit for your own project -------------
ROADS = Path("data/processed/Osogbo_Road_Lines.gpkg")
ROADS_LAYER = "Osogbo_Road_Lines"
FACILITIES_CSV = Path("data/raw/health_facilities.csv")
DEM = Path("data/raw/dem.tif")
NDVI = Path("data/processed/ndvi.tif")
WORKING_CRS = "EPSG:32631"
REACH_M = 2000
OUT_DIR = Path("month-03/week-14/outputs")
# -------------------------------------------------------------------------------

OUT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(OUT_DIR / "pipeline.log", mode="w"),
        logging.StreamHandler(),
    ],
)

logging.getLogger("pyogrio").setLevel(logging.WARNING)
log = logging.getLogger("pipeline")


def load():
    """Read every input and report how many rows each one has."""
    roads = rt.load_layer(ROADS, ROADS_LAYER)
    facilities = rt.load_points_from_csv(FACILITIES_CSV)

    log.info("Loaded %d roads and %d facilities", len(roads), len(facilities))
    return roads, facilities


def prepare(roads, facilities):
    """Put both vector layers in the working CRS with valid geometry."""
    roads = rt.prepare(roads, WORKING_CRS)
    facilities = rt.prepare(facilities, WORKING_CRS)

    log.info("Reprojected everything to %s", WORKING_CRS)
    return roads, facilities


def analyse(roads, facilities):
    """Compute road length, facility proximity, and raster summaries."""
    roads = rt.add_length_km(roads, out_col="length_km", decimals=2)
    roads = rt.nearest_facility_km(
        roads, facilities, out_col="nearest_facility_km", decimals=2
    )
    roads = rt.facilities_within_buffer(
        roads, facilities, REACH_M, out_col="facilities_within_2km"
    )
    roads = rt.percent_road_beyond(
        roads, facilities, REACH_M, out_col="pct_beyond_2km"
    )
    roads = rt.road_raster_mean(roads, DEM, "mean_elev_m", decimals=1)
    roads = rt.road_raster_mean(roads, NDVI, "mean_ndvi", decimals=3)

    log.info("Analysis complete")
    return roads


def check(roads, facilities):
    """Test results against things that must be true, and warn if not."""
    if roads.empty or facilities.empty:
        log.warning(
            "One or more layers is empty (roads=%d, facilities=%d)",
            len(roads),
            len(facilities),
        )

    if (roads["length_km"] <= 0).any():
        log.warning("Some road features have zero or negative length")
    else:
        log.info("Check passed: all %d roads have positive length", len(roads))

    pct = roads["pct_beyond_2km"].dropna()
    if ((pct < 0) | (pct > 100)).any():
        log.warning("Some percentages are outside 0 to 100")
    else:
        log.info("Check passed: every percentage is between 0 and 100")


def export(roads, facilities):
    """Write the dataset, a table and a map into the outputs folder."""
    roads.to_file(OUT_DIR / "road_facility_indicators.gpkg", layer="road_indicators")
    table = roads.drop(columns="geometry")
    table.to_csv(OUT_DIR / "road_facility_indicators.csv", index=False)

    fig, ax = plt.subplots(figsize=(7, 8))
    roads.plot(
        ax=ax,
        column="pct_beyond_2km",
        cmap="YlOrRd",
        legend=True,
        legend_kwds={"label": "% of road beyond 2 km from facility"},
    )
    facilities.plot(ax=ax, color="#0B1F33", markersize=10)
    ax.set_title("Health facility reach along roads")
    ax.set_axis_off()
    fig.savefig(OUT_DIR / "facility_reach_map.png", dpi=150, bbox_inches="tight")
    log.info("Wrote outputs to %s", OUT_DIR)

def main():
    """Run the five stages in order: this is the table of contents."""
    start = time.perf_counter()
    roads, facilities = load()
    roads, facilities = prepare(roads, facilities)
    roads = analyse(roads, facilities)
    check(roads, facilities)
    export(roads, facilities)
    log.info("Pipeline finished in %.1f seconds", time.perf_counter() - start)


if __name__ == "__main__":
    main()