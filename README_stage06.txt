Stage 06 — copy these folders into your existing Maldives_Geospatial_ML project, not into a new nested project.
Open notebooks/06_infrastructure_elevation_screening.ipynb using the existing .venv.
Install: python -m pip install geopandas pyogrio
Data:
copernicus_dsm_30m_aoi.tif — derived public GLO-30 DSM, nearest neighbour EPSG:32643/30m, separate from 10m spectral grid.
OSM GeoPackage — public Geofabrik Maldives PBF retrieved 2026-12-21, building and highway features, selected within a buffered bounding box then reprojected to EPSG:32643. Notebook clips to exact AOI. OSM 2026 vs satellite 2021 is a temporal mismatch.
Source DSM: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N04_00_E073_00_DEM/Copernicus_DSM_COG_10_N04_00_E073_00_DEM.tif
Source OSM: https://download.geofabrik.de/asia/maldives-latest.osm.pbf
© OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright
Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
This is low-elevation screening, not risk assessment or flood prediction.
