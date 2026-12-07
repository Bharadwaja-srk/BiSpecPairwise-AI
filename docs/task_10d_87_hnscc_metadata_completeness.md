# Task 10D.87 — HNSCC Metadata Completeness

**Dataset:** GSE164690; local canonical data/processed/hnscc.h5ad.

| Metadata item | Local evidence | Completeness/status | Impact |
| --- | --- | --- | --- |
| GEO accession and study | GEO GSE164690; original Kürten et al. study | Verified at study level | Establishes source context, not local cell-level truth by itself |
| Canonical cell and gene dimensions | 143,441 × 2,000 | Verified from local AnnData | Complete for the saved checkpoint only |
| Cell identifiers | 143,441 unique obs_names | Verified | Cell IDs can align labels in the local table |
| Library/sample ID | obs sample; 51 unique values | Complete locally; library-level | One cell can be assigned to a local source library |
| Cluster label | obs leiden; 27 categories, no missing labels | Complete locally | Numeric computational IDs only |
| Cluster table alignment | 143,441 rows; one-to-one cell_id join; all sample_id and cluster values match AnnData | Verified | Existing label join is intact |
| GSM mapping | Every local sample string begins with a GSM present in data/hnscc_geo_fraction_manifest.csv | Verified for 51/51 libraries | Enables source-level fraction mapping |
| HN case group | Sample suffix and manifest reconcile to HN01–HN18 | Verified as source-study case labels; not direct patient identifiers | 18 study groups, not 51 independent people |
| Tissue/fraction | Manifest labels PBL, CD45+, CD45−; mapped from GSM source records | Verified at library level | Must keep PBL and tumor-derived fractions separate |
| Fraction availability by case | PBL 18, CD45+ 18, CD45− 15; HN02–HN04 have no CD45− library | Verified from manifest | Not all cases contribute every fraction |
| Local cell count by fraction | PBL 37,782; CD45+ 63,202; CD45− 42,457 | Verified by joining all local cells to manifest | Local post-QC composition; not original study sample counts |
| HPV status | GEO/study cohort summary reports 6 HPV+ and 12 HPV− cases | Study-level only; not attached to AnnData | No HPV-stratified cluster analysis performed |
| Treatment | Original study describes treatment-naïve patients | Study-level only | No per-cell treatment field or outcome |
| Patient ID | No direct patient_id column; HN case label is a study pseudonym | Partially available | Do not treat HN codes as globally unique identifiers |
| Full clinical metadata | Not present in canonical obs | Missing | No outcome or clinical subgroup analysis |
| Normal head-and-neck reference | No healthy head-and-neck samples in the local 51-library crosswalk | Missing | Tumor-versus-normal tissue analysis blocked; PBL is not a substitute |
| Independent patient replication | 18 HN case groups in source study; participant non-overlap with external reference cohorts not established | Partially available | Group-aware descriptive summaries can be reported; cross-study independence unverified |
| Original-study cell count reconciliation | GEO reports 134,606 cells; local raw checkpoint 151,680 and canonical checkpoint 143,441, with 8,239 local QC exclusions | Unresolved | Local cell count differs from GEO series summary by 8,835; exact retained barcode set has not been compared |

## Interpretation

All 51 local sample/library IDs map to the local manifest. The manifest’s GSM-to-HN case/fraction mapping is traceable to GEO sample records and the original study. The AnnData does not store a direct fraction or cell-type column; the fraction is attached only through the verified library crosswalk. The cluster outputs contain all libraries without fraction filtering.

The labels HN01–HN18 are case-group labels from this study. They are usable for grouping these local records at study level, but they are not direct patient identifiers for cross-cohort linkage. No clinical patient identifiers, treatment outcomes or normal head-and-neck specimens were inferred.
