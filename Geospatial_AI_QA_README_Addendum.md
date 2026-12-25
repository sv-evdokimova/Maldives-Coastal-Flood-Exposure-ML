## Geospatial annotation and AI quality assurance

This independent portfolio experiment extends the Maldives Coastal Flood Exposure ML project with a manual CVAT reference assessment. It evaluates land-cover classification, not the accuracy of the coastal inundation model.

### Data and QA workflow

- Sentinel-2 L2A scene `S2B_43NCE_20210302_0_L2A`; 10 m output grid (EPSG:32643).
- Four 512 x 512 tiles; 32 manually drawn polygons, 6,429 unique labeled pixels.
- Zero invalid geometries, positive-area within-tile polygon overlaps, duplicate/conflicting reference pixels or NoData conflicts in the recorded checks; seven small polygons flagged.
- Export CVAT XML, recover geographic coordinates through affine metadata, rasterize masks, align model/reference codes, deduplicate pixels and inspect distance to training data.
- Reference labels are manually interpreted, not field-verified.

### Annotation guidelines

| Label | Definition |
|---|---|
| Water | Open water, lagoons and submerged shallow water |
| Vegetation | Homogeneous vegetated land |
| Built-up | Artificial surfaces, buildings, paved areas and runway; XML alias Built_App |
| Bare / sparse | Exposed dry sand or soil, sparse vegetation |

Exclude NoData, clouds, shadows and uncertain mixed pixels. Avoid overlaps; prefer homogeneous patches with at least nine pixel centers and flag smaller polygons. Preserve georeferencing and record the pixel mask and class mapping. Do not use the model predictions to draw reference labels.

### Spatial holdout experiment

The initial manual reference set had 84 direct training overlaps. Removing reference pixels within 100 m of training samples retained only 3,714 pixels, dominated by water; two land classes were absent. We instead removed training samples within 100 m of the reference pixels and refit CatBoost using the original settings. This retained 11,118 of 12,000 training samples (92.65%) and all four classes. The original and refitted models were compared on the same 6,429 reference pixels.

| Metric | Original CatBoost | Spatial holdout (100 m) | Change (percentage points) |
|---|---:|---:|---:|
| Accuracy | 0.9340 | 0.9286 | -0.54 |
| Balanced accuracy | 0.6381 | 0.6103 | -2.78 |
| Macro F1 | 0.6568 | 0.6150 | -4.18 |
| Mean IoU | 0.5424 | 0.5032 | -3.93 |

| Class | Reference pixels | Original F1 | Holdout F1 | Holdout IoU |
|---|---:|---:|---:|---:|
| Water | 5641 | 0.9882 | 0.9882 | 0.9766 |
| Vegetation | 256 | 0.3974 | 0.3254 | 0.1943 |
| Built-up | 364 | 0.4501 | 0.4073 | 0.2558 |
| Bare / sparse | 168 | 0.7914 | 0.7389 | 0.5859 |

### Interpretation and limitations

Accuracy is dominated by the water class (87.74% of reference pixels); macro F1 and mean IoU are more informative across the four classes. Land-class errors warrant further review. This is a retrospective, same-scene, purposively sampled agreement assessment, not an independent regional accuracy estimate. No field validation or inter-annotator reliability assessment was conducted. The next step is a fixed protocol evaluated on an independently labeled scene.

### Reproducibility

Use notebooks 04 and 05 for model training and original prediction, and notebooks 09 and 10 for CVAT preparation and QA. Key outputs: `cvat/qa/holdout_model_comparison.csv`, `cvat/qa/holdout_class_comparison.csv`, and `models/catboost_spatial_holdout_100m.cbm`. Check paths and notebook filenames against the local repository before publishing.

### Portfolio description

Performed manual CVAT land-cover annotation and geospatial QA for Sentinel-2 imagery; validated polygon geometry, NoData and pixel alignment, calculated class-level precision, recall, F1 and IoU, identified spatial leakage risk and designed a 100 m training-exclusion experiment. Compared two CatBoost models on a shared 6,429-pixel manual reference dataset and documented limitations and corrective actions.
