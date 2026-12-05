import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask


def load_layer(path, layer=None):
    """Read a vector layer, refusing one that is empty or has no CRS."""
    data = gpd.read_file(path, layer=layer)
    if data.empty:
        raise ValueError(f"{path} has no features")
    if data.crs is None:
        raise ValueError(f"{path} has no CRS; set it before running")
    return data


def load_points_from_csv(path, lon_col="longitude", lat_col="latitude"):
    """Turn a CSV with coordinate columns into a point layer in EPSG:4326."""
    table = pd.read_csv(path)
    missing = {lon_col, lat_col} - set(table.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    return gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(table[lon_col], table[lat_col]),
        crs="EPSG:4326",
    )


def prepare(layer, crs):
    """Reproject a layer and repair any invalid geometry."""
    layer = layer.to_crs(crs)
    layer["geometry"] = layer.make_valid()
    return layer


def add_length_km(roads, out_col="length_km", decimals=2):
    """Add each road segment's length in kilometres."""
    roads[out_col] = (roads.geometry.length / 1000).round(decimals)
    return roads


def nearest_facility_km(roads, facilities, out_col="nearest_facility_km", decimals=2):
    """Add distance in km from each road geometry to the nearest health facility."""
    nearest = gpd.sjoin_nearest(
        roads[["geometry"]], facilities[["geometry"]], how="left", distance_col="d"
    )
    nearest = nearest[~nearest.index.duplicated(keep="first")]
    roads[out_col] = (nearest["d"] / 1000).round(decimals)
    return roads


def facilities_within_buffer(roads, facilities, distance_m, out_col="facilities_nearby"):
    """Count health facilities within distance_m of each road feature."""
    buffers = roads[["geometry"]].copy()
    buffers["geometry"] = buffers.geometry.buffer(distance_m)
    joined = gpd.sjoin(
        facilities[["geometry"]],
        buffers.reset_index().rename(columns={"index": "_road_idx"}),
        how="inner",
        predicate="within",
    )
    counts = joined.groupby("_road_idx").size().rename(out_col)
    roads[out_col] = roads.index.map(counts).fillna(0).astype(int)
    return roads


def percent_road_beyond(roads, facilities, distance_m, out_col="pct_beyond"):
    """Add percentage of each road's length farther than distance_m from any facility."""
    reach = facilities[["geometry"]].copy()
    reach["geometry"] = reach.buffer(distance_m)
    reach = reach.dissolve()
    outside = roads.geometry.difference(reach.geometry.iloc[0])
    road_len = roads.geometry.length
    pct = np.where(road_len > 0, (outside.length / road_len) * 100, np.nan)
    roads[out_col] = np.round(pct, 1)
    return roads


def road_raster_mean(roads, raster_path, out_col, decimals=2):
    """Add the mean raster value overlapping each road geometry, ignoring nodata."""
    with rasterio.open(raster_path) as src:
        shapes = roads.to_crs(src.crs).geometry
        means = []
        for geom in shapes:
            try:
                cells, _ = mask(src, [geom], crop=True, filled=False)
                means.append(float(cells.mean()) if cells.count() > 0 else np.nan)
            except ValueError:
                means.append(np.nan)
    roads[out_col] = np.round(means, decimals)
    return roads

def clean_name(name):
    """Make a place or facility name comparable: no outer spaces, capitals, no hyphens."""
    return str(name).strip().upper().replace("-", " ")