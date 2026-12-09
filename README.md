# MLSC-Net — v0.1 research repository starter

Mathematical Modeling and MRI-Based Quantitative Analysis of Multilevel Spinal Disc Herniation, Spinal Canal Stenosis, and Neural Compression.

## Data provenance
- SPIDER v4, van der Graaf et al., Zenodo: https://doi.org/10.5281/zenodo.10159290 (CC BY 4.0).
- Associated Scientific Data article: https://doi.org/10.1038/s41597-024-03090-w.
- RSNA LumbarDISC, future external evaluation: https://www.kaggle.com/competitions/rsna-2024-lumbar-spine-degenerative-classification/data (separate access and reuse terms apply).

Raw MRI and patient-level records are not committed. Download from the canonical provider. Cite both SPIDER references and retain attribution. SPIDER provides sagittal segmentations and per-disc degeneration labels, not a direct ground truth of neural compression. A geometric proxy is not a clinical pressure measurement.

## Run (Python 3.10+; no third-party dependencies for this starter)

```bash
python scripts/download_data.py --mode metadata
python scripts/audit_metadata.py
python scripts/download_data.py --mode masks
# Optional full dataset (about 3.8 GB):
python scripts/download_data.py --mode all
python -m unittest discover -s tests -v
```

All files are checked against the MD5 checksums recorded in the data manifest. Metadata audit produces only aggregate row counts, field names and blank counts. The downloader has local fixture tests; clinical data have not been downloaded or analyzed in this starter release.

## Planned research modules (not implemented yet)
- Physical-coordinate mask geometry and level mapping, patient-wise MRI series selection.
- Independent and multilevel statistical models; patient-grouped splits and confidence intervals.
- MRI segmentation and classification, external validation on compatible labels.
- Results, figures, tables, manuscript and reproducibility documentation.

No clinical results or accuracy claims are included in v0.1.
