# MLSC-Net — v1.3 research manuscript and reproducibility

Multilevel MRI-derived geometric modeling of lumbar disc herniation and spinal narrowing. This research repository contains separate, complementary analyses, not a validated patient-specific neural compression system.

## Completed analyses
- SPIDER v4 (https://doi.org/10.5281/zenodo.10159290): 218 patients, 447 reference masks, 1,090 disc observations; 70 positive herniation labels. Nested patient-grouped CV: multilevel ROC-AUC 0.7778, AP 0.2093; local 0.7310, 0.1346.
- AISSLab v3 (https://doi.org/10.17632/rgb77xm3jf.3): archived 2,979 aggregate foraminal annotations. L4-L5 dominates all ordinal exceedance thresholds descriptively. This is not patient-level validation. Later releases differ.
- Figshare healthy reference (https://doi.org/10.6084/m9.figshare.c.7372564): 196 verified root landmark sets from 14 healthy adults. Landmark extent, not thickness or compression.
- Dimensionless Euler-Bernoulli/Winkler surrogate: 18 hypothetical cases, second-order numerical convergence. Not calibrated to patient tissue or loads.

## Reproduction
Use Python 3.11 and the dependency versions specified in each GitHub Actions workflow.

```bash
python -m pip install numpy==2.2.6 scipy==1.15.3 pandas==2.2.3 scikit-learn==1.6.1 SimpleITK==2.5.0 openpyxl==3.1.5
python -m unittest discover -s tests -v
python scripts/download_data.py --mode masks
python scripts/audit_metadata.py
python scripts/clinical_inventory.py
python scripts/extract_geometry.py
python scripts/multilevel_cv.py
python scripts/robustness.py
python scripts/neural_cv.py
python scripts/nested_cv.py
python scripts/aisslab_aggregate.py
python scripts/ordinal_dominance.py
python scripts/figshare_reference.py
python scripts/figshare_schema.py
python scripts/nerve_reference_geometry.py
python scripts/mechanical_surrogate.py
```

See [results](results/README.md), [workflows](.github/workflows), and [working manuscript](manuscript/SPIDER_working_manuscript.md). Raw clinical images and patient-level rows are not committed. External axial disease data require authorized access; no direct pathological neural compression or clinical stenosis prediction has been validated. The repository is private; access for review must be arranged. Author declarations require confirmation.
