# GIS Geometry Editor

A Python desktop tool to edit WKT geometries in CSV files.

## Features

* Swap coordinates (XY ↔ YX)
* Optional coordinate rounding
* Preview first 5 rows of input and output
* Geometry preview map
* Export to:

  * CSV
  * GeoJSON
  * Shapefile

## Installation

```bash
pip install -r requirements.txt
```

## Run

```bash
python giseditor.py
```

## Libraries Used

* pandas
* shapely
* geopandas
* matplotlib
* tkinter
