# Maldives-Coastal-Flood-Exposure-ML
## About

Earth Observation and Geospatial Machine Learning for coastal flood exposure screening in Greater Malé, Maldives. Sentinel-2, CatBoost, spatial validation and uncertainty analysis.

## Research question
Can Sentinel-2 spectral data support reproducible land-cover classification around Malé and Hulhumalé, and later help screen infrastructure exposure? Stage 1 is real-scene discovery, quality check and harmonized input preparation; there is no trained model or accuracy claim yet.

Study window: 73.45–73.60°E, 4.14–4.30°N (WGS84); January–April 2021 to align approximately with annual ESA WorldCover 2021 labels. The area contains a large percentage of ocean. Later sampling and validation will control for imbalance, spatial leakage and shoreline mixed pixels. Reference products are not independent ground truth; we will establish separate validation labels and document uncertainty. Malé is an initial study area, not nationwide Maldives coverage.

## Quick start (macOS, Python 3.11 or 3.12)
Open the extracted project folder in VS Code. In the integrated terminal:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m ipykernel install --user --name maldives-gis --display-name "Python (Maldives GIS)"
```
Windows PowerShell: use `py -3.12 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` instead of the first two commands, then the remaining commands above.

Install/enable the Python and Jupyter extensions in VS Code if needed. Open `notebooks/01_data_inventory.ipynb` and select the Python (Maldives GIS) kernel or the `.venv` interpreter. Run each cell in order. The included catalog snapshot allows inventory inspection without internet. Set REFRESH=True only if you want to query the real public STAC service again. Set DOWNLOAD=True after reviewing candidates to acquire cropped rasters; this requires internet access to AWS S3. No credentials or API keys required for this public service. A full tile is not deliberately downloaded: rasterio requests windows from COGs.

## Output
- `data/catalog/stac_items.geojson`: source STAC features, with query provenance.
- `data/catalog/scene_inventory.csv`: candidate inventory. Cloud percentage initially applies to the whole Sentinel tile; it is not the AOI cloud percentage.
- `data/processed/sentinel2_reflectance.tif`: six reflectance bands, AOI crop, if remote reading succeeds.
- `data/processed/scl.tif`: categorical scene classification at 10 m output grid (native 20 m).
- `data/processed/scene_provenance.json`: selected source, candidate clear fractions, scale/offset and grid.
Satellite bands: Blue, Green, Red, NIR (10 m); SWIR1, SWIR2 (20 m). Nearest resampling on the common UTM 43N grid avoids interpolating across cloud/land or category boundaries; no extra information is created by the 10 m output grid. Exclude all SCL categories except vegetation, bare/not vegetated and water (4,5,6). Review RGB and mask visually; ocean-heavy clear coverage can mask cloudy land. Do not equate clear fraction to model accuracy.

## Sources
- Earth Search v1: https://earth-search.aws.element84.com/v1 ; collection sentinel-2-l2a, public COGs; https://element84.com/geospatial/introducing-earth-search-v1-new-datasets-now-available/
- Sentinel-2 L2A band documentation: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/S2L2A.html
- ESA WorldCover 2021 (later training reference): https://esa-worldcover.org/en/data-access
- SCL classification and cloud masking: Sentinel-2 L2A documentation above.
- Source reflectance is radiometrically scaled using each STAC item's metadata, without guessing the offset.
- No credentials are stored, and no data are fabricated.

## Scope of following stages
2. Reference map and separate validation labels.
3. NDVI, NDWI, NDBI, feature matrix, stratified spatial samples.
4. Random Forest / CatBoost, spatial train-test blocks and metrics.
5. Infrastructure exposure screening, uncertainty and documented GitHub deliverables.

## Tests
`python -m unittest discover -s tests -v` (tests catalog sorting and filtering on synthetic fixture only; not evidence of real imagery). 

 ## Repository structure

├── aldives-Coastal-Flood-Exposure-ML/
├── data/
├── models/
├── notebooks/
├── outputs/
├── src/
├── tests/
├── figures/
├── reports/
│   └── Greater_Male_Coastal_Exposure_Report.pdf
├── .gitignore
├── requirements.txt
└── README.md

