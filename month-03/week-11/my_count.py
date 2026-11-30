from pathlib import Path
import geopandas as gpd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"

roads_file = DATA_DIR / "Osogbo_Road_Lines.gpkg"

roads = gpd.read_file(
    roads_file,
    layer="osogbo_road_lines"
)

# Load health facilities
health = gpd.read_file(
    "data/processed/Osogbo_Health_Facilities.gpkg",
    layer="facilities"
)

# Reproject both layers to UTM Zone 31N
roads = roads.to_crs("EPSG:32631")
health = health.to_crs("EPSG:32631")

# Create 100-metre buffers around roads
roads["geometry"] = roads.geometry.buffer(100)

# Spatial join
joined = gpd.sjoin(
    health,
    roads,
    how="left",
    predicate="within"
)

# Count facilities within each road buffer
counts = joined.groupby("index_right").size()

# Attach counts to road buffers
roads["facility_count"] = (
    roads.index.map(counts).fillna(0).astype(int)
)

# Print results
print(roads[["facility_count"]])

# Total-counted check
print(
    "Total facility-buffer matches:",
    roads["facility_count"].sum()
)

print(
    "Total facilities in original layer:",
    len(health)
)

# Save output
roads.to_file(
    "data/processed/Osogbo_Road_Facility_Count.gpkg",
    driver="GPKG"
)

print("Road facility count saved successfully!")
