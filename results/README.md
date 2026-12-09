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
