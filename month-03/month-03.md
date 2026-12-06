# Month 3: Geospatial Python and automation

## The question
- Distance from each road to the nearest health facility.
- Number of health facilities within a 2 km buffer.
- Percentage of road length beyond the 2 km facility coverage area.

## What the pipeline does
The pipeline runs across five stages to ingest, standardize, analyze, and summarize spatial accessibility data:
1. **Ingest & validate:** Loads road 1. Ingest and validate: Loads the road network and health facility locations, checking that the datasets are valid and contain features.
2. **Reproject and prepare:** Reprojects both datasets to a metric coordinate reference system (UTM Zone 31N, EPSG:32631) and fixes invalid geometries.
3. **Spatial analysis:** Calculates road lengths, distances to the nearest health facility, facility counts within a 2 km buffer, and road coverage beyond facility reach. It also calculates average elevation and NDVI along roads.
4. **Accessibility assessment:** Evaluates road proximity to health facilities and identifies areas with potential accessibility gaps.
5. **Export and reporting:** Generates CSV and GeoPackage outputs, a facility reach map, and a pipeline execution log

## How to run it
1. Clone the repository and run `uv sync` to install the environment
2. Put the input files in place (see `data-notes.md` [data_notes](data/raw/) for sources)
3. From the repository root: `uv run month-03/week-14/my_pipeline.py`
4. Check the `month-03/week-14/outputs/` [week-14](month-03/week-14) folder for the generated CSV, GeoPackage, map and pipeline log.

## Inputs
| File | Source | Notes |
|---|---|---|
| `Osogbo_Road_Lines.gpkg` / `.shp` | OpenStreetMap (QuickOSM/Overpass) / GRID3 | Road network used for proximity/access context |
| `health_facilities.gpkg` / `.csv` | GRID3 / Health facility dataset | Point locations of health facilities |

## Outputs
| File | What it holds |
|---|---|
| `outputs/road_facility_indicators.csv` |  Road lengths, nearest facility distances, facility counts and other accessibility indicators |
| `outputs/road_facility_indicators.gpkg` | Road network with computed accessibility indicators |
| `outputs/facility_reach_map.png` | Map showing health facility coverage and road accessibility |

| `outputs/pipeline.log` | Pipeline execution records and analysis status |

## Findings
The analysis processed 3,747 road features and 41 health facilities across Osogbo. It evaluated road lengths, distances to the nearest health facility, the number of facilities within a 2 km buffer, road coverage beyond facility reach, and average elevation and NDVI values along roads. The pipeline completed successfully and generated the CSV, GeoPackage and accessibility map.

## Limitations
**Euclidean vs. travel time:** Straight-line distance does not account for actual travel routes, traffic congestion, road conditions or terrain.
**Facility capacity and quality:** Health facilities are treated equally, without considering staffing, equipment, operating hours, bed capacity or service quality.
**Spatial and temporal data accuracy:** Road networks and health facility locations may contain missing, outdated or inaccurate information.
**Road coverage:** Proximity to a road does not necessarily mean easy access, as road conditions and connectivity may affect movement.
**Population data:** Population exposure and ward-level population estimates were not included because the analysis focused only on roads and health facilities.

## Weekly work
- [Week 10](month-03/week-10/) GeoPandas
- [Week 11](month-03/week-11/) CRS and spatial operations
- [Week 12](month-03/week-12/) Rasters
- [Week 13](month-03/week-13/) Batch processing
- [Week 14](month-03/week-14/) Pipeline

