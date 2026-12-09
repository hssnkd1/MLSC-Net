# Multilevel MRI-Derived Geometric Modeling of Lumbar Disc Herniation and Spinal Canal Narrowing

**Working manuscript — completed SPIDER analysis only.** The broader original title remains conditional on acquisition of independently annotated stenosis and neural compression outcomes.

## Abstract
Quantitative MRI provides an opportunity to examine associations between lumbar disc morphology and canal geometry across adjacent spinal levels. This retrospective computational study investigated whether neighboring-level geometric information improves classification of radiologically annotated disc herniation. Reference segmentation masks and clinical gradings from the public SPIDER dataset were analyzed. Physical-coordinate measurements comprised disc volume, superior–inferior extent and a canal slab area proxy. Five patient-disjoint folds were used to compare logistic regression and a small multilayer perceptron with local and multilevel features. Patient-cluster bootstrap intervals were calculated on fixed out-of-fold predictions. Among 218 patients, 447 masks and 1,090 disc-level observations were analyzed; 70 discs were labeled as herniated. Herniation was associated with a 17.92% lower level-adjusted geometric mean canal area proxy (95% CI, −26.06% to −7.81%; 1,041 complete observations). Full multilevel logistic regression achieved ROC-AUC 0.7766 versus 0.7304 for local geometry (paired difference 0.0462; 95% CI, 0.0076–0.0841). A reduced multilevel model achieved ROC-AUC 0.7865 and average precision 0.2108 in exploratory same-cohort ablation. The corresponding reduced neural model achieved ROC-AUC 0.7762. Nested patient-grouped feature and regularization selection yielded ROC-AUC 0.7778 versus 0.7310 for local geometry and average precision 0.2093 versus 0.1346. Adjacent-level geometry may provide complementary information for disc-level herniation classification. These findings concern reference-mask geometry and internal validation; clinical stenosis severity, direct neural compression and external generalizability were not established.

**Keywords:** lumbar MRI; disc herniation; quantitative geometry; multilevel modeling; patient-grouped validation; spinal canal.

## 1. Introduction
Lumbar disc herniation is a morphological abnormality that may coexist with canal or foraminal narrowing. Imaging features and clinical symptoms should not be treated as interchangeable. Standard nomenclature distinguishes herniation from generalized disc bulging [1]. MRI grading systems for central canal stenosis also rely on anatomical relationships that are not captured by a single geometric measurement [2]. Consequently, a quantitative model should distinguish morphological labels, geometric proxies and independently adjudicated clinical endpoints.

Public MRI resources such as SPIDER [3,4] provide reference segmentations and radiological gradings. The question examined here is whether neighboring disc geometry improves a transparent disc-level classifier beyond the anatomical level and local morphology. This is not a claim of priority over all prior multilevel imaging methods; a systematic literature review remains necessary. The study contributes a reproducible physical-coordinate pipeline, a controlled local-versus-multilevel comparison and patient-aware uncertainty analysis.

## 2. Materials and methods
### 2.1 Data and cohort
SPIDER version 4 [3,4] was acquired from Zenodo, with MD5 verification of the official metadata and mask archives. The grading table contained 1,520 unique patient–level rows across all annotated levels. The primary analysis used relative caudal-to-cranial disc labels 1–5, not universal absolute vertebral names. Reference masks, not automatically segmented raw MR images, formed the model input. Multiple series were aggregated by within-patient, within-level feature medians. All clinical rows remained local to the runner; only aggregate reports were retained.

### 2.2 Geometric formulation
Let M_{pi} denote the voxels of disc i for patient p, and let T be the physical voxel-to-world linear transform. Disc volume is

V_{pi} = |M_{pi}| |det(T)|. (1)

Equation (1) accounts for voxel spacing and image orientation. Let z denote the superior–inferior physical coordinate and δz the projected voxel support. The superior–inferior extent is

D_{pi} = max(z) − min(z) + δz. (2)

Equation (2) is not a perpendicular anatomical disc height. With z_{pi} the median disc coordinate and C the canal mask, a slab area proxy is

Ahat_{pi} = |det(T)| / h × sum_{v in C} 1[z_{pi}−h/2 ≤ z_v < z_{pi}+h/2]. (3)

The slab length h was fixed at 10 mm. Equation (3) was evaluated only when the slab was covered by the observed canal coordinate range. This metric is not the clinical axial thecal-sac area, intraneural pressure or nerve-root deformation.

### 2.3 Multilevel model
The local feature vector contains the relative level, volume, extent and canal proxy. The multilevel vector appends the geometric measurements from immediate cranial and caudal neighbors within the same patient. The classifier estimates

P(Y_{pi}=1 | x) = sigmoid(b + βᵀ x_{pi} + γ₋ᵀ x_{p,i−1} + γ₊ᵀ x_{p,i+1}). (4)

Y is the radiological herniation label. Neighbor features are not causal interactions. The implemented pipeline includes median imputation with missingness indicators, standardization and L2-regularized logistic regression. The reduced exploratory model excludes SI extent. Baselines comprise level-only logistic regression, local logistic regression and local random forest. Small MLPs with 16 and 8 tanh hidden units, L-BFGS and fixed alpha=10 were compared using three fixed seeds; predictions were averaged. All imputation, scaling and fitting occurred inside the training folds.

### 2.4 Evaluation and association analysis
Five stratified group folds separated patients. Pooled out-of-fold ROC-AUC, average precision and Brier score were computed. For the original comparison 500 patient-cluster bootstrap draws of fixed out-of-fold predictions estimated intervals; the neural benchmark used 1,000. These intervals do not include full model-refitting variability. For the canal association, complete observations were analyzed using

log(Ahat_{pi}) = a + b_H Y_{pi} + Σ_{j=2}^5 b_j 1[i=j] + ε_{pi}. (5)

The adjusted geometric mean difference is 100(exp(b_H)−1) percent. Equation (5) adjusts for relative level only. Patient-cluster bootstrap used 2,000 draws. Sensitivity analyses removed relative level 1 or SI extent. Reduced feature choices are exploratory and not independently validated.

## 3. Results
### 3.1 Clinical inventory
Across all annotated levels, the dataset contained 72 herniated discs among 1,520 grading rows. Among 218 patients, 65 had at least one recorded herniation; six had two or more. The primary five-level geometric cohort contained 1,090 discs and 70 positive labels (6.42%). Thus the study evaluates disc-level classification using neighboring geometry, not a dedicated multilevel-herniation diagnostic endpoint.

### 3.2 Quantitative geometry
Table 1 summarizes median geometric measurements. Canal proxy availability was 1,041/1,090; all 49 missing measurements occurred at relative level 1.

**Table 1. Median geometric measurements by relative level.**

| Level | Volume (mm³) | SI extent (mm) | Canal proxy (mm²) | Canal n |
|---|---:|---:|---:|---:|
| 1 | 7981.45 | 23.90 | 133.45 | 169 |
| 2 | 9443.34 | 15.25 | 161.79 | 218 |
| 3 | 9264.79 | 11.74 | 167.82 | 218 |
| 4 | 8304.64 | 11.82 | 200.10 | 218 |
| 5 | 6626.54 | 11.93 | 232.76 | 218 |

The adjusted geometric mean canal proxy was 17.92% lower for herniated discs (95% CI −26.06% to −7.81%; 67 positives among 1,041 observations). Excluding level 1 yielded −20.22% (95% CI −31.37% to −7.52%; 49 positives among 872 observations).

### 3.3 Classification
Table 2 reports pooled patient-grouped out-of-fold metrics; no threshold-based diagnostic claims are made.

**Table 2. Model comparison on the five-level SPIDER cohort.**

| Model | ROC-AUC | AP | Brier |
|---|---:|---:|---:|
| Level only | 0.6955 | 0.0999 | 0.05878 |
| Local logistic | 0.7304 | 0.1360 | 0.05812 |
| Local random forest | 0.7281 | 0.1442 | 0.05828 |
| Multilevel logistic | 0.7766 | 0.1954 | 0.05642 |
| Reduced multilevel logistic | 0.7865 | 0.2108 | 0.05556 |
| Local MLP | 0.7253 | 0.1301 | 0.05805 |
| Multilevel MLP | 0.7660 | 0.1967 | 0.05636 |
| Reduced multilevel MLP | 0.7762 | 0.2021 | 0.05608 |

The original multilevel-versus-local logistic AUC difference was 0.0462 (95% CI 0.0076–0.0841). Multilevel MLP versus local MLP improved AUC by 0.0406 (95% CI 0.0030–0.0823). The reduced MLP underperformed reduced logistic regression by 0.0103 AUC (95% CI −0.0208 to −0.0004).

Excluding level 1 gave reduced multilevel logistic AUC 0.8027 but AP 0.2247, compared with local reduced AP 0.2536. The multilevel advantage therefore depends on the analysis population and metric.

### 3.4 Secondary descriptive ordinal analysis of published foraminal stenosis counts

The 2,979 annotations described in the AISSLab v3 release [5] were analyzed as an aggregate table, not as independent patients or as an external test of the SPIDER classifier. For a level i and grade threshold k, define

T_i(k) = sum_{j=k}^3 N_{ij} / sum_{j=0}^3 N_{ij}, k = 1, 2, 3. (6)

For any nondecreasing finite ordinal score w, summation by parts yields

E[w(Y_i)] = w(0) + sum_{k=1}^3 [w(k)−w(k−1)] T_i(k). (7)

Thus the empirical first-order dominance of one level at all grade thresholds implies dominance of its expected score for every nondecreasing scoring rule. This avoids relying on equally spaced severity categories. Table 3 reports the exceedance proportions.

**Table 3. Published foraminal stenosis annotation distributions and computed exceedance proportions.**

| Level | Annotations | Any stenosis (%) | Moderate or severe (%) | Severe (%) |
|---|---:|---:|---:|---:|
| L1–L2 | 571 | 5.78 | 0.88 | 0.00 |
| L2–L3 | 686 | 16.47 | 5.25 | 2.04 |
| L3–L4 | 795 | 40.25 | 19.75 | 7.80 |
| L4–L5 | 649 | 61.02 | 34.51 | 17.10 |
| L5–S1 | 278 | 38.85 | 14.39 | 7.55 |

L4–L5 exhibited the largest empirical exceedance proportion at all thresholds, with a minimum margin over any other level of 20.77, 14.77 and 9.30 percentage points, respectively. The counts are not patient-level prevalence and do not establish statistical significance, direct compression, or transportability. The SPIDER relative level numbering is not automatically mapped to this absolute level numbering. Different datasets and units of observation preclude pooling.

### 3.5 Nested validation of feature-set and regularization selection

To reduce optimism from choosing reduced features on the same data, a nested patient-grouped experiment selected full versus reduced feature sets and regularization C ∈ {0.01, 0.1, 1, 10} by pooled inner-fold average precision. Four inner folds were contained within each of five outer training partitions. All preprocessing was fitted inside the relevant training partition. Table 4 presents pooled outer-fold predictions.

**Table 4. Nested patient-grouped validation.**

| Model | ROC-AUC | Average precision | Brier score |
|---|---:|---:|---:|
| Level only | 0.6959 | 0.1026 | 0.05882 |
| Local geometry | 0.7310 | 0.1346 | 0.05821 |
| Multilevel geometry | 0.7778 | 0.2093 | 0.05579 |

The paired multilevel-minus-local differences were 0.04676 in ROC-AUC (95% patient-cluster interval [0.00826, 0.08794]), 0.07472 in average precision ([0.01870, 0.14825]), and −0.00241 in Brier score ([−0.00513, 0.00009]). These 2,000 bootstrap draws operate on fixed outer-fold predictions, not fully refitted nested pipelines. Candidate feature sets were informed by earlier analyses of this cohort; no independent validation is implied. These nested estimates are the principal comparison; fixed-model and ablation results are secondary.

### 3.6 Healthy nerve-root reference inventory

An independent open anatomical dataset of 14 healthy adults [6] was acquired from Figshare. A verified subset contains 56 two-column CSV files (28 SNR and 28 CNR files, with rows indexed by slice), 2,316 Slicer markup JSON files declaring LPS coordinates, and an XLSX workbook with one sheet (34 rows, 15 columns). The CSV files describe image quality, not root mechanical measurements. The reference archive is not a disease cohort and does not establish neural compression. All 196 nerve-root landmark files (14 subjects × 7 levels × 2 sides) passed the coordinate checks. Because the markups were Fiducial point sets rather than explicitly ordered curves, we computed the maximum Euclidean distance between annotated points, D=max_{a,b}||r_a−r_b||₂, and superior–inferior span, Z=max_a z_a−min_a z_a. Neither is nerve-root thickness, arc length, or compression. Each subject's bilateral median was computed first, followed by the cohort median. Table 5 summarizes these descriptive values.

**Table 5. Healthy nerve-root landmark extents (mm; 14 subjects at each level).**

| Root | Median maximum inter-landmark distance | Median SI span |
|---|---:|---:|
| L1 | 65.00 | 63.54 |
| L2 | 86.60 | 85.44 |
| L3 | 93.38 | 92.57 |
| L4 | 83.34 | 82.67 |
| L5 | 78.81 | 77.54 |
| S1 | 70.18 | 69.78 |
| S2 | 63.86 | 63.36 |

These values reflect the spatial extent of the annotated landmarks, not a normative clinical threshold. The subjects are unrelated to the SPIDER or AISSLab cohorts, and spinal nerve-root labels are distinct from disc-level labels. No cross-cohort geometric alignment or diagnosis is attempted. Exact report: results/nerve_reference_geometry.json; execution: https://github.com/hssnkd1/MLSC-Net/actions/runs/48405319576.

### 3.7 Illustrative dimensionless mechanical sensitivity experiment

A simply supported Euler–Bernoulli beam on a Winkler foundation [7] was used as a mathematical surrogate for transverse loading. Let x=Lξ, u=Lw, κ=kL⁴/(EI), and f=qL³/(EI). The dimensionless boundary-value problem is w''''+κw=f on (0,1), with w=w''=0 at both endpoints (8). The imposed load consists of one or two unit-amplitude Gaussian peaks at ξ=0.35 and optionally 0.65. Foundation stiffness κ ∈ {0,100,1000} and normalized width s ∈ {0.04,0.08,0.12} were varied. The observed healthy landmark SI spans are recorded only as reference coordinate scales; they are not beam lengths or calibrated mechanical inputs.

The finite-difference Dirichlet Laplacian A has eigenvalues λ_j=4n² sin²(jπ/(2n)), j=1,...,n−1. Equation (8) is discretized as (A²+κI)w=f and diagonalized by the orthonormal discrete sine transform. The positive eigenvalues establish invertibility for κ≥0. A manufactured sine solution at κ=100 verified second-order convergence: relative L2 errors were 7.9270e−4, 1.9817e−4, 4.9541e−5, 1.2385e−5 and 3.0963e−6 at n=32,64,128,256,512, respectively. Observed orders were approximately 2.0000. The 18 loading scenarios yielded relative 512-versus-1024-grid differences below 5.21e−6. Superposition residual was 1.06e−17.

**Table 6. Normalized peak response for fixed Gaussian width 0.08.**

| κ | Single load max abs(w) | Double load max abs(w) | Single max abs(w'') | Double max abs(w'') |
|---:|---:|---:|---:|---:|
| 0 | 0.00358069 | 0.00711597 | 0.03967885 | 0.06980734 |
| 100 | 0.00179657 | 0.00351467 | 0.02305005 | 0.03425449 |
| 1000 | 0.00038345 | 0.00063672 | 0.00840411 | 0.00686512 |

The double-load scenario applies twice the approximate total load at equal peak amplitude, rather than holding total force fixed. Larger support stiffness reduced peak response for these scenarios; peak curvature did not invariably increase with a second load. These are hypothetical nondimensional outputs, not MRI-measured displacement, nerve strain, tissue stress, contact pressure or patient-specific results. The verification establishes numerical correctness of this idealization only. It is not evidence of actual neural compression or measured mechanical coupling among disc levels. Full report: results/mechanical_surrogate.json; run https://github.com/hssnkd1/MLSC-Net/actions/runs/48405830643.

## 4. Discussion
Adjacent-level geometry improved the original local logistic and MLP comparators on the same cohort. The modest absolute AP values and small number of positive discs caution against clinical deployment. The simpler reduced logistic model achieved the best full-cohort metrics among tested models, but the reduction was motivated by same-cohort exploration and requires independent confirmation. No neural superiority is established.

Several factors limit interpretation: segmentation reference masks may encode pathology-associated shape; missing canal measurements are concentrated at one level; SI extent is an orientation-sensitive measurement; transitional anatomy complicates absolute numbering; radiological herniation is not necessarily symptomatic; the association model controls only relative level; internal cross-validation is not external validation. The data contain too few patients with multiple recorded herniations for a dedicated multilevel disease classifier. Direct root compression and clinically graded stenosis were not tested. The proposed expansion to a separately annotated axial cohort is not part of these reported results.

## 5. Conclusion
MRI-derived multilevel geometry provides an interpretable basis for exploratory disc-level herniation classification. The observed associations and local-versus-multilevel comparison justify further independent evaluation, but do not demonstrate clinical diagnostic performance for stenosis or direct neural compression.

## Data and code availability
SPIDER v4 is available at https://doi.org/10.5281/zenodo.10159290. Code and aggregate outputs are stored at https://github.com/hssnkd1/MLSC-Net (private at the time of drafting; public availability must not be claimed until access is changed). Exact execution reports: results/multilevel_cv.json, results/robustness.json and results/neural_cv.json. No new participants were recruited by this computational study. Institutional ethics requirements, authorship, funding and competing-interest declarations must be confirmed before submission.

## References (verified starter sources; literature review to be expanded)
[1] Fardon et al. Lumbar disc nomenclature: version 2.0. The Spine Journal, 2014. https://doi.org/10.1016/j.spinee.2014.04.022
[2] A new grading system of lumbar central canal stenosis on MRI. Skeletal Radiology. https://doi.org/10.1007/s00256-011-1102-x
[3] Lumbar spine segmentation in MR images: a dataset and challenge. Scientific Data, 2024. https://doi.org/10.1038/s41597-024-03090-w
[4] SPIDER dataset version 4. Zenodo. https://doi.org/10.5281/zenodo.10159290

[5] AISSLab, Medical Spine Sagittal MRI Dataset for Segmentation and Foraminal Stenosis detection, version 3, https://doi.org/10.17632/rgb77xm3jf.3. Published aggregate table source: https://github.com/AISSLab2025/LSS-MRI-AISSLab-Dataset. Later release counts may differ.

[6] An open-access lumbosacral spine MRI dataset with enhanced spinal nerve root structure resolution. Scientific Data, 2024. https://doi.org/10.1038/s41597-024-03919-4. Data: https://doi.org/10.6084/m9.figshare.c.7372564.

[7] Stress-Based FEM in the Problem of Bending of Euler–Bernoulli and Timoshenko Beams Resting on Elastic Foundation. https://pmc.ncbi.nlm.nih.gov/articles/PMC7832909/.

**Status:** Working methods and results manuscript; not submission-ready. No fabricated results from external cohorts.
