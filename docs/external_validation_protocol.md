# External cohort protocol

SPIDER is the development cohort, with reference-mask geometry and a binary herniation outcome. The axial and sagittal Mendeley stenosis collections are candidate new tasks; neither is an established external test of the existing herniation classifier. Check possible overlapping participants before treating them as independent. LSMA-PQR has report-derived pathology mentions; disc compression/degeneration is not a nerve-root compression label.

## Data acquisition
Use the versioned DOI landing pages in data/external_sources.json. Run scripts/external_access.py to check public manifest availability. The documented Mendeley API may require OAuth; supply a valid, authorized access token locally if needed or download from the provider UI under its terms. Do not publish raw medical images, patient identifiers, or signed links.

## Pre-specified analysis
1. Verify archives and annotation dictionaries; inventory unique patients, exact level, side, region, and grade. Separate missing from normal.
2. Use matching axial masks and calibrated spacing to compute canal area. Ensure image/mask/annotation alignment. Do not equate sagittal slab proxy with axial thecal-sac area.
3. Define ordinal outcomes using the source grading scale, retaining distinct central, lateral and foraminal labels. Multiple slices per patient/level require documented aggregation.
4. Establish patient-disjoint folds before feature normalization, imputation, training or model selection. For any genuinely independent validation freeze model and preprocessing first.
5. Report per-region weighted kappa, macro F1, ordinal MAE, class counts, and patient-cluster intervals. Compare AP diameter-only and local versus multilevel geometry. Evaluate label definitions for incorporation bias if AP diameter is part of grade assignment.
6. Do not equate foraminal stenosis with direct nerve-root compression; use an independently annotated direct compression endpoint or state its absence.

No external cohort data or results are claimed by this protocol.
