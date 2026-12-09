# Results

## Verified metadata acquisition
- Dataset: SPIDER v4, DOI 10.5281/zenodo.10159290.
- Run: https://github.com/hssnkd1/MLSC-Net/actions/runs/48399584895
- 447 MRI series metadata rows, 39 fields; 1,520 disc-level grading rows, 10 fields. All grading cells are nonblank; this is not evidence of valid coding or clinical ground truth.
- Birth date blank in 328 series rows. No patient-level records are committed.
- `metadata_audit.json` preserves the aggregate output from the successful run. No geometric modeling or predictive evaluation completed yet.

## Clinical inventory
- Verified run: https://github.com/hssnkd1/MLSC-Net/actions/runs/48399831288
- `clinical_summary.json` and `clinical_by_source_level.csv` transcribe selected aggregate results from the retrieved workflow artifact. 218 patients, 447 MHA masks, 1,520 unique patient-level grade records; 72 herniated discs, six patients with multilevel herniation across all annotated levels.
- Relative source level identifiers retained. Transitional anatomy prevents assuming fixed vertebral names for every patient.
- Geometry extraction is a separate experiment; no diagnostic pressure or neural compression measurements are claimed.

## MRI reference-mask geometry
- Successful run: https://github.com/hssnkd1/MLSC-Net/actions/runs/48400343901; artifact ID 16333074914.
- 447 masks read; 218 patients; 1,090 matched patient-level discs, 1,041 canal proxy observations.
- `geometry_by_level.csv` transcribes selected medians and counts from the verified artifact. Missing subgroup values indicate suppression for n<5. Level 1 SI extent is unusually large and must be investigated; SI extent is not perpendicular disc height. The canal slab metric is not clinically measured axial thecal-sac area.
- The new multilevel experiment uses only geometry and relative level as predictors of herniation, with grouped CV. No clinical stenosis or nerve compression accuracy is claimed.

## Multilevel classification experiment
- Verified run: https://github.com/hssnkd1/MLSC-Net/actions/runs/48400928138; artifact 16333975160.
- 218 patients, 1,090 discs, 70 positive labels. Five patient-disjoint folds, fixed hyperparameters.
- Pooled out-of-fold ROC-AUC: level-only 0.6955042; local geometry 0.7304062; multilevel geometry 0.7765966; local random forest 0.7280952.
- Paired AUC improvement multilevel minus local 0.0461905 (patient bootstrap on fixed predictions, 95% CI [0.0075581, 0.0840926]). Average precision 0.1954402 for multilevel vs 0.1360289 for local.
- Full machine-readable report: `multilevel_cv.json`. Internal exploratory classification from reference masks, not independent clinical diagnostic validation. Direct neural compression/clinical stenosis outcomes remain unavailable.
- `scripts/robustness.py` tests level-adjusted canal proxy association and exclusion of level 1 / SI extent; its workflow is separate.

## Robustness and association
- Successful run: https://github.com/hssnkd1/MLSC-Net/actions/runs/48401380049. Exact output archived as `robustness.json`.
- Level-adjusted geometric mean canal proxy difference for herniated vs nonherniated discs: -17.9216% (95% patient-cluster bootstrap CI [-26.0636%, -7.8059%], n=1041, 67 positives); after excluding relative level 1: -20.2230% (CI [-31.3669%, -7.5189%], n=872, 49 positives).
- Removing SI extent improves full-cohort multilevel ROC-AUC from 0.776597 to 0.786513 (AP 0.210803); this is exploratory same-cohort feature selection. With level 1 excluded, reduced multilevel ROC-AUC 0.802688 but AP 0.224726 is below reduced local AP 0.253602. No universal superiority claim.
- All missing canal proxy measurements occur at relative level 1 (49/218). Complete-case association is adjusted for relative level only, not a causal or diagnostic analysis.
- A fixed small MLP benchmark (`scripts/neural_cv.py`) has been implemented; results require successful workflow completion.

## Neural benchmark
- Successful run: https://github.com/hssnkd1/MLSC-Net/actions/runs/48401963575; exact output archived as `neural_cv.json`.
- Local MLP ROC-AUC 0.725308; multilevel MLP 0.765952; reduced multilevel MLP 0.776218. Full logistic 0.776597; reduced logistic 0.786513 (AP 0.210803, Brier 0.055562). No convergence warnings. MLP predictions averaged over three fixed seeds.
- Paired multilevel minus local MLP AUC difference 0.040644 (95% fixed-OOF patient bootstrap interval [0.002976,0.082345]); reduced MLP minus reduced logistic -0.010294 ([-0.020752,-0.000376]). No neural superiority claim. Reduced model is a candidate selected using exploratory same-cohort ablation, not independently validated.
- External cohort acquisition and label harmonization remain separate; see `docs/external_validation_protocol.md`.

## Nested validation and healthy reference geometry
- `nested_cv.json`: run 48404359914; ROC-AUC 0.777787 vs 0.731022, AP 0.209273 vs 0.134551 for multilevel vs local. Candidate sets informed by prior same-cohort exploration.
- `figshare_schema.json`: run 48405128532; 56 image-quality CSVs, 2,316 LPS markup JSONs.
- `nerve_reference_geometry.json`: run 48405319576; 196 valid fiducial root landmark sets in 14 healthy subjects. Maximum inter-landmark distance and SI span, not thickness, arc length, or compression. No disease validation.

## Dimensionless mechanical sensitivity
- Successful run https://github.com/hssnkd1/MLSC-Net/actions/runs/48405830643; exact output `mechanical_surrogate.json`.
- 18 hypothetical scenarios; verified second-order convergence and linear superposition. Loads and support stiffness are arbitrary normalized inputs; double loads are not force-matched to single loads. The model is an idealized beam, not a calibrated neural compression model.
