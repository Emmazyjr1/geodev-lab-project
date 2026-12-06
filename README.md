# geodev-lab-project
GIS spatial accessibility analysis of health facilities, road networks coverage in Osogbo LGA, Osun State.

## What's in here

```
<project-name>/
├── Month-1/
├── docs/
│   ├── 01-project-brief.md      Week 1
│   ├── 02-data-notes.md         Week 2
│   ├── 03-CRS, Reprojection and Area Calculation.md   Week 3
│   ├── 04-Analysis-&-Results.md  Week 4
│   └── Health_Facilities_Accessibility_Map.png
│   ├── month-1-summary.md

├── data/           
│   └── processed/               
│   ├── roads.gpkg
│   ├── wards.gpkg
├── raw/
├── lga_facilities/
│   ├── health_facilities.csv
│   ├── ward_population.csv

├── Month-3/
├── week-10
├── week-11
├── Week-12
├── Week-13

├── screenshots/
│   └── Week5.png
│   └── check.py.png
│   └── week7.png
│   └── week8.png
│   └── week9.png

├── src/geodev_lab_project
│    ├── .gitignore

│   ├── hello.py      Week 5
│   ├── check.py      Week 6
│   ├── project.toml  Week 6
│   ├── uv.lock       Week 6
│   ├── analyse.py    Week 7
│   ├── wards.csv     Week 7
│   ├── mydata.csv    Week 8
│   ├── inspect_data.py     Week 8
│   ├── summary.py     Week 9
│   ├── uv.lock
│   └── wards.csv
```
The data is not in this repository. Every source is linked in
[the project brief](/Month-1/docs/01-project-brief.md).

![Health Accessibility Map](/Month-1/docs/Health_Facilities_Accessibility_Map.png)


## Progress

## Month 1: GIS Foundations And Data Ecosystem
- [x] Week 1, project brief with a source link for every dataset
- [x] Week 2, data downloaded, opened and described
- [x] Week 3, reprojected, clipped and quality checked
- [x] Week 4, first spatial analysis, checked four ways

## Month 2: Development Environment And Early Python
- [x] Week 5, set up python, VS code and the terminal. Hello.py runs [week 5](hello.py)
- [x] Week 6, Environments and project setup with uv [week 6](check.py)
- [x] Week 7, Python, the six ideas [week 7](analyse.py)
- [x] Week 8, Python, files and data : Completed inspect_data.py to summarize GIS spatial accessibility analysis data for Osogbo LGA, Osun State, focusing on the area_wrong and area_km2 fields. [week 8](inspect_data.py)
- [x] week 9, Consolidation and refactoring : This week, I learned how to refactor my Python code by breaking a program into smaller, reusable functions. I created separate functions to read CSV data, clean numerical values, and calculate summary statistics such as count, smallest value, largest value, and average. This practical strengthened my understanding of writing clean, reusable code and showed me how Python can support geospatial data analysis and future GIS automation tasks. [week 9](summary.py)
      
## Month 2 Key Lessons:
- Breaking a program into smaller functions
- Reading and processing CSV datasets using Python
- Cleaning numerical values before analysis
- Using loops and dictionaries to summarise multiple columns
- Improving code readability without changing existing behaviour.

## Month 3: Geospatial Python And Automation
- [x] **Week 10, Geopandas, layers as tables** [week-10 files](month-03/week-10)
### week-10-my_notes

[`my_explore.py`](month-03/week-10/my_explore.py) was used to inspect the Osogbo_Road_Lines GeoPackage, examine its attributes, geometry types, CRS, and spatial extent.

**Results:**
- **Total features:** 3,747
- **Columns:** 25
- **Geometry type:** MultiLineString (3,747)
- **CRS:** EPSG:32631
- **Spatial bounds:** Min X: 668098.95, Min Y: 850807.03, Max X: 677309.46, Max Y: 863086.26

[`my_points.py`](month-03/week-10/my_points.py) was used to read the health facilities CSV file, convert longitude and latitude coordinates into spatial Point geometries, and save the data as a GeoPackage

**Results:**
- **Total facilities:** 91

[`my_join.py`](month-03/week-10/my_join.py) was used to assess the proximity of health facilities to the road network by calculating the nearest road distance for each facility.

**Results:**
- Health facilities: 91, Road features: 3,747, Total road length: 674.74 km, CRS: EPSG:32631
- Nearest road distance: Calculated for each health facility in metres and the first five facilities recorded distances of 8.36 m, 8.75 m, 29.72 m, 6.49 m, and 20.05 m respectively.

[`my_map.py`](month-03/week-10/my_map.py) was used to visualise the road network and health facility locations on a single map, ensuring both layers share the same CRS.

**Result:**
- Saves the map as facilities_map.png in [month-03](month-03/week-10/).

- [x] **Week 11, Coordinate Reference Systems and Spatial Operations in Code** [week-11 files](month-03/week-11)
### week-11-my_notes
[`my_crs.py`](month-03/week-11/my_crs.py) was used to estimate the appropriate UTM CRS, reproject the road network, and calculate individual and total road lengths in kilometres.

**Results:**
- Estimated UTM CRS: EPSG:32631, Total road length: 674.74 km, First road feature length: 0.326 km
  
[`my_count.py`](month-03/week-11/my_count.py) was used to perform a spatial join between health facilities and road polygons, counting the number of facilities within each polygon.

**Results:** Road polygons: 3,747, Health facilities: 91, Facilities counted: 0

[`my_validity.py`](month-03/week-11/my_validity.py) was used to check the road network for invalid geometries and repair them using make_valid().

**Results:** 
Invalid geometries before fixing: 0
Invalid geometries after fixing: 0
All 3,747 road geometries were valid.
No geometry repairs were required.

[`my_reach.py`](month-03/week-11/my_reach.py) was used to calculate the distance from each road feature to its nearest health facility using a spatial nearest join.

**Results:** 
Minimum distance: 0.00034 km (0.34 m), Maximum distance: 2.08 km, Average distance: 0.40 km
nearest_health_facility.gpkg contains road features and their distances to the nearest health facilities.

- [x] **Week 12, Rasters and Rasterio** [week-12 files](month-03/week-12)
## week-12-my_notes
[`my_inspect.py`](month-03/week-12/my_inspect.py) was used to inspect the Digital Elevation Model (DEM) raster and retrieve its spatial and technical metadata.

**Results:** 
Dimensions: 252 × 333 pixels
Bands: 1
Data type: Int16
CRS: EPSG:32631
Pixel size: Approximately 30.55 × 30.80 metres
NoData value: -32768

[`my_index.py`](month-03/week-12/my_index.py) was used to calculate the Normalized Difference Vegetation Index (NDVI) from Landsat 8 red (Band 4) and near-infrared (Band 5) imagery

**Results:** 
Band 4: File found successfully.
Band 5: File found successfully.
Minimum NDVI: -4635.4
Maximum NDVI: 3883.0
Mean NDVI: 0.3484

[`my_zonal.py`](month-03/week-12/my_zonal.py) was used to calculate the mean elevation and NDVI values within 500-metre buffers around each road feature.

**Results:**
road_zonal_statistics.csv, containing mean elevation and NDVI values for the road features in [week-12 files](month-03/week-12).

[`my_plot_ndvi.py`](month-03/week-12/my_plot_ndvi.py)

**Results:**
- Saves the map as ndvi_map.png in [month-03](month-03/week-12/).


- [x] **Week 13, Batch processing and automation** [week-13 files](month-03/week-13)
## week-13-my_notes
[`my_batch.py`](month-03/week-13/my_batch.py) was used for Vector data reprojection, NDVI calculation from Landsat satellite imagery, and Health facility spatial analysis using existing my_count.py script

**Results:**
- Reprojected vector files: GeoPackages saved in data/processed/reprojected/ using EPSG:32631, 
- NDVI raster files: Calculated NDVI maps saved as GeoTIFFs in data/processed/ndvi/.
- Health facility count: Road buffer layer with a facility_count column, saved as Osogbo_Road_Facility_Count.gpkg by your my_count.py script.
- Summary report: my_batch_summary.csv, recording each operation and its success or failure.
- Log file: my_batch_run.log, recording processing activities and errors in [week-13 files](month-03/week-13).

## week-14-my_notes
[`road_tools.py`](month-03/week-13/road_tools.py) contains reusable functions for loading, preparing, and analysing road, health facility, raster data and help automate road network analysis and health facility accessibility assessment.

**Results:**
- load_layer() – Loads road data from a vector file.
- load_points_from_csv() – Loads health facility coordinates from a CSV.
- prepare() – Reprojects data and fixes invalid geometries.
- add_length_km() – Calculates road lengths in kilometres.
- nearest_facility_km() – Calculates the distance from each road to its nearest health facility.
- facilities_within_buffer() – Counts health facilities within a specified distance of each road.
- percent_road_beyond() – Calculates the percentage of roads outside the health facility coverage area.
- road_raster_mean() – Calculates average raster values along roads, such as elevation or NDVI.
- clean_name() – Standardises text by removing extra spaces and converting it to uppercase.

[`my_pipeline.py`](month-03/week-13/my_pipeline.py) automates the complete road and health facility accessibility analysis by loading the data, reprojecting it, calculating road lengths and facility distances, analysing 2 km coverage, extracting elevation and NDVI values, validating results, and exporting the final GeoPackage, CSV, map, and log files.

**Results:**
- Roads loaded      3,747
- Health facilities loaded	41
- CRS	EPSG:32631
- Analysis	Completed
- Road length check	Warning (Empty geometries, Invalid or degenerate line geometries, Road features containing only one coordinate, Duplicate coordinates forming zero-length lines)
- Accessibility percentage check	Passed
- Output export	Successful
- Execution time	9.2 seconds

## Weekly work
- [Week 10](month-03/week-10/) GeoPandas
- [Week 11](month-03/week-11/) CRS and spatial operations
- [Week 12](month-03/week-12/) Rasters
- [Week 13](month-03/week-13/) Batch processing
- [Week 14](month-03/week-14/) Pipeline
---



#  Author
Emmazy_Jr
