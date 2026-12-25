# Cross-platform geospatial annotation QA
## Greater Malé, Maldives — Sentinel-2 land-cover segmentation

**Author:** Svetlana Evdokimova  
**Project:** [Maldives Coastal Flood Exposure ML](https://github.com/sv-evdokimova/Maldives-Coastal-Flood-Exposure-ML)  
**Date:** 25 December 2026  
**Study type:** Independent portfolio project; exploratory repeat-annotation quality assessment.

## 1. Objective

Evaluate geometric integrity, raster-mask quality, and repeat-label agreement across CVAT and Label Studio using four 512 × 512 Sentinel-2 L2A image tiles from the existing Greater Malé study area. The four land-cover classes are Water, Vegetation, Built-up, and Bare / sparse.

Both sets of annotations were produced by the same annotator. The exercise demonstrates a cross-platform annotation and review workflow, not a comparison of the inherent accuracy of the two software platforms.

## 2. Workflow

1. Created polygon annotations in CVAT and Label Studio and exported XML and JSON, respectively.
2. Checked annotation completeness; recovered a cancelled Label Studio task and verified that all four tiles were included.
3. Harmonized class names (CVAT's `Built_App` mapped to `Built-up`).
4. Converted Label Studio's percentage-based coordinates to pixel coordinates using x = width × x% / 100 and y = height × y% / 100. An initial missing scale factor was detected by automated bounds validation and corrected.
5. Validated geometry, image bounds, class IDs, and polygon area.
6. Rasterized polygons on the same tile pixel grid using the pixel-center rule. Detected overlaps and excluded conflicting pixels. Masked NoData using the magenta sentinel pixels in the shared annotation input images; the resulting tile-level NoData percentages matched the prior CVAT workflow.
7. Calculated annotation coverage and class agreement on jointly labeled, valid pixels only, using CVAT as a comparison reference rather than independently verified ground truth.
8. Examined disagreement locations on the original RGB image and both annotation masks.

Tools: CVAT, Label Studio, Python, Jupyter, NumPy, pandas, Shapely, Rasterio, scikit-learn, Matplotlib, and Seaborn.

## 3. Annotation integrity

| QA measure | CVAT | Label Studio |
|---|---:|---:|
| Tiles | 4 | 4 |
| Polygons | 32 | 46 |
| Valid labeled tile pixels | 6,429 | 14,327 |
| Invalid geometries | 0 | 0 |
| Out-of-bounds polygons | 0 | 0 |
| Cross-class raster conflicts | 0 | 0 |
| NoData conflicts | 0 | 0 |

Six Label Studio polygons had geometric areas below 9 pixel². They were flagged for review, not excluded automatically. Label Studio also had no detected same-class raster overlaps.

The larger Label Studio labeled area (2.23× the CVAT labeled pixel count) reflects sampling coverage, not higher accuracy.

## 4. Spatial coverage

| Tile | CVAT pixels | Label Studio pixels | CVAT only | Label Studio only | Common pixels | Union pixels | Coverage IoU |
|---|---:|---:|---:|---:|---:|---:|---:|
| tile_01 | 4,005 | 3,258 | 3,784 | 3,037 | 221 | 7,042 | 0.0314 |
| tile_02 | 452 | 1,944 | 401 | 1,893 | 51 | 2,345 | 0.0217 |
| tile_03 | 320 | 2,814 | 320 | 2,814 | 0 | 3,134 | 0.0000 |
| tile_04 | 1,652 | 6,311 | 1,648 | 6,307 | 4 | 7,959 | 0.0005 |
| **Total** | **6,429** | **14,327** | **6,153** | **14,051** | **276** | **20,480** | **0.0135** |

Coverage IoU is the number of jointly labeled pixels divided by the union of labeled pixels, independent of class. Only 1.35% of the union was jointly labeled; 221 of the 276 common pixels (80.07%) came from tile_01. These are counts on the analyzed tile grids, not a count of independent spatial observations.

The sparse selections were made separately in the two tools. Unlabeled pixels must not be interpreted as classification errors.

## 5. Agreement on the common support

### Confusion matrix

Rows represent CVAT reference labels and columns represent Label Studio labels.

| CVAT / Label Studio | Water | Vegetation | Built-up | Bare / sparse |
|---|---:|---:|---:|---:|
| Water | 143 | 0 | 0 | 0 |
| Vegetation | 0 | 93 | 0 | 0 |
| Built-up | 0 | 0 | 37 | 0 |
| Bare / sparse | 0 | 0 | 3 | 0 |

### Class-level metrics

| Class | CVAT support | Precision | Recall | F1 | IoU |
|---|---:|---:|---:|---:|---:|
| Water | 143 | 1.000 | 1.000 | 1.000 | 1.000 |
| Vegetation | 93 | 1.000 | 1.000 | 1.000 | 1.000 |
| Built-up | 37 | 0.925 | 1.000 | 0.961 | 0.925 |
| Bare / sparse | 3 | Undefined | 0.000 | 0.000 | 0.000 |

Precision for Bare / sparse is undefined because no jointly labeled pixel received this class in Label Studio.

### Overall metrics

| Metric | Value |
|---|---:|
| Observed pixel agreement | 0.9891 (273/276) |
| Balanced agreement (macro recall) | 0.7500 |
| Macro F1 | 0.7403 |
| Mean class IoU | 0.7312 |
| Cohen's kappa | 0.9818 |
| Coverage IoU | 0.0135 |

The high observed agreement and kappa are descriptive of this limited, common pixel support. The lower macro F1 and mean IoU reflect the complete disagreement for the sparsely represented Bare / sparse class. None of these metrics estimates the accuracy of the ML model or regional accuracy.

## 6. Disagreement review and likely cause

All three disagreeing pixels occur in tile_04: CVAT classified them as Bare / sparse, whereas Label Studio classified them as Built-up. The zoomed RGB view shows a small, bright surface surrounded by mixed-looking vegetation and nearby NoData pixels.

A plausible explanation is ambiguity between exposed substrate and artificial surfaces at the 10 m output pixel scale, potentially compounded by mixed pixels. The adjacent NoData reduces useful visual context but does not itself constitute a NoData conflict. This interpretation is a hypothesis; the RGB image alone cannot establish the true land-cover class. No reference labels were changed merely to increase agreement.

For future reviews, use harmonized decision guidance for bare ground versus built-up surfaces, consult appropriate higher-resolution reference imagery or additional spectral features when available, and retain unresolved ambiguous pixels as uncertain in a separate QA record.

## 7. Limitations and follow-up

- This is same-annotator repeat agreement, not independent inter-annotator reliability.
- Spatial coverage overlap is very small, uneven across tiles and sparse for Bare / sparse (three pixels). Adjacent pixels are spatially dependent.
- Coverage IoU measures selected-area overlap rather than boundary accuracy; annotation areas were not predefined jointly in this exploratory exercise.
- No regional accuracy, model accuracy, or causal attribution to either annotation tool is supported.

A controlled follow-up should predefine common evaluation regions, include sufficient spatially distributed examples of all four classes, complete both annotation passes without displaying the other pass's labels, and assess both class agreement and boundary agreement. An independent annotator or verified reference would be needed for inter-annotator reliability or accuracy assessment.

## 8. Reproducibility

The analysis is implemented in `11_label_studio_annotation_qa.ipynb`.

Expected QA output files (relative to the project root):

- `label_studio/qa/geometry_qa.csv`
- `label_studio/qa/raster_qa.csv`
- `label_studio/qa/label_studio_masks.png`
- `label_studio/qa/cross_platform_support.csv`
- `label_studio/qa/cross_platform_confusion_matrix.csv`
- `label_studio/qa/cross_platform_confusion_matrix.png`
- `label_studio/qa/cross_platform_class_metrics.csv`
- `label_studio/qa/cross_platform_metrics.csv`
- `label_studio/qa/cross_platform_class_agreement.png`
- `label_studio/qa/annotation_disagreements.csv`
- `label_studio/qa/tile_04_disagreement_analysis.png`

Check these files locally before publishing. Raw Label Studio exports may contain annotator IDs, timestamps and local paths; publish only reviewed, appropriately sanitized artifacts.

## Conclusion

The exercise demonstrates practical experience in satellite-image polygon annotation, cross-platform data conversion, automated geometry and raster QA, class harmonization, repeat-annotation agreement metrics, and spatial disagreement review. The exploratory results reveal the importance of common spatial support and adequate representation of minority classes in geospatial annotation QA.

