# Task 10D.121 — HNSCC `safety_score` Evidence and Normal-Reference Assessment

**Date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Primary HNSCC Dataset:** GEO `GSE164690` (Kürten et al., *Nature Communications* 2021)  
**Preserved Biological Validation Status:** `PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only` (`6` Supported — broad lineage only / `14` Partially supported / `4` Ambiguous / `3` Not assessable / `0` Unsupported; **`HUMAN SCIENTIFIC REVIEW PENDING`**)  
**HNSCC `safety_score` Verdict:** **NOT COMPUTABLE FROM EXISTING EVIDENCE** (`computable_from_existing_evidence = false`); **COMPUTABLE ONLY AFTER APPROVED EXTERNAL NORMAL TISSUE + HARMONIZATION (`true`) OR SCIENTIFICALLY UNDEFINED PENDING FEATURE/SCIENTIFIC-OWNER RESOLUTION (`true`)**

---

## 1. Executive Summary

All `9` HNSCC rows in [precomputed_features_hnscc.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/precomputed_features_hnscc.json) (`build_feature_store/1.0`, `GSE164690`) are marked `feature_status: "incomplete"` strictly because `safety_score` (`FEATURE_ORDER[5]`) is `NaN` across **`9/9` (`100%`) rows** (`normal_split: "unavailable"`). While the other `10` canonical features contain finite numeric floats in all `9/9` rows, the HNSCC feature store cannot be repaired by imputation or internal dataset relabeling and remains blocked by **both** missing normal tissue and secondary HNSCC preprocessing flaws.

Key verified findings:

1. **Zero legitimate normal head-and-neck tissue exists locally or in `GSE164690`:** Reconciling [hnscc_geo_fraction_manifest.csv](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/hnscc_geo_fraction_manifest.csv) (`51` GSM libraries across `18` `HN` cases) against [hnscc_leiden.h5ad](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/processed/hnscc_leiden.h5ad) (`143,441 × 33,545` integer counts) yields `0` unmatched cells: **`63,202` `CD45+`** (`18` libraries), **`42,457` `CD45-`** (`15` libraries; `HN02`–`HN04` lack `CD45-`), and **`37,782` `PBL`** (`18` libraries), with **`0` normal head-and-neck mucosal libraries**.
2. **`PBL` is scientifically and programmatically disallowed as normal tissue:** `PBL` is circulating peripheral blood leukocytes. Empirically inside `hnscc_leiden.h5ad`, `EGFR` (`0.00%` detected) and `LGR5` (`0.00%`) are silent in `PBL` versus `CD45-` (`12.92%` and `1.39%`), while immune checkpoints (`TIGIT` `5.87%`, `LAG3` `3.58%`, `CTLA4` `1.39%`) reflect peripheral lymphocytes rather than healthy mucosal parenchyma. Programmatically, [provenance.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/feature_engineering/provenance.py) raises `ValueError` whenever `PBL`, `peripheral blood`, or `blood` is passed as a normal comparator.
3. **Legacy HNSCC feature rows also suffer `PBL` contamination and raw-count scale bias:** Re-joining the stored `populations` in [precomputed_features_hnscc.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/precomputed_features_hnscc.json) to [hnscc_leiden.h5ad](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/processed/hnscc_leiden.h5ad) reproduces every stored cell count (`9/9` exact match) and proves **`8/9` rows include `1` to `1,007` `PBL` cells** (only `ERBB2__ERBB3` has `0`), computed on unnormalized integer counts rather than `log1p(CP10k)` over unvalidated `leiden` cluster IDs.
4. **Cited external datasets `GSE103322` and `GSE172577` do not supply an adjacent/healthy normal mucosal baseline:** Neither dataset exists locally (`0` data files vs `13` and `12` doc citations), `GSE103322` (`~5,902` Smart-seq2 cells, oral cavity primary + lymph-node metastases) lacks paired/healthy normal mucosal biopsies and mismatches `10x` UMI scale, and `GSE172577` (`6` primary OSCC tumor biopsies) is tumor-only. Public `10x` progression atlas `GSE181919` (`9` surrounding normal mucosa `NL` specimens) is a potential conditional candidate, not yet acquired or harmonized.
5. **Engineering readiness vs biological readiness are strictly separated:** Fail-closed software guards in schema validation, feature loading, serving (`HTTP 422`/`503`), and readiness Gate `G6` are **complete and working as designed**. Conversely, HNSCC feature validity and biological readiness remain **blocked** (`0` complete HNSCC feature rows, `0` accepted pairwise labels, `HUMAN SCIENTIFIC REVIEW PENDING`).

Machine-readable deliverables produced by [audit_hnscc_safety_score.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/scripts/task_10d_121/audit_hnscc_safety_score.py):
- [task_10d_121_hnscc_safety_score_audit.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_121_hnscc_safety_score_audit.json)
- [task_10d_121_hnscc_safety_score_evidence_matrix.csv](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_121_hnscc_safety_score_evidence_matrix.csv)

---

## 2. Canonical 11-Feature Contract and HNSCC Store Audit

### 2.1 Position in Canonical `FEATURE_ORDER`

Source of truth: [feature_schema.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/feature_engineering/feature_schema.py) and [task_10d_104_pairwise_data_contract.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_104_pairwise_data_contract.md). Every training, evaluation, and inference vector requires all `11` finite `float64` features in exact order:

`target_activity_1`, `target_activity_2`, `single_ratio_max`, `single_ratio_min`, `double_positive`, **`safety_score` (`index 5`)**, `pathway_similarity`, `pathway_shared_count`, `gene_embedding_similarity`, `gene_embedding_distance`, `pearson_correlation`.

Schema entry for `safety_score`:
- **Type & range:** `float`, `(-inf, inf)`
- **Description:** `"Harmonic-mean tumor-vs-normal score dx*dy/(dx+dy)"`
- **Source:** `"tumor+normal expression (safety.py)"`
- **Store missing policy:** `"0.0 when dx+dy==0; else nan"`
- **Training / serving gate:** Must be finite (`ml/data/pairwise.py:validate_feature_matrix`, `ml/data/feature_contract.py:load_feature_store`, `ml/training/readiness.py` Gate `G6`, `ml/service/app.py` `HTTP 422`/`503`, `backend/app/services/ml_service.py` `HTTP 503`).

### 2.2 HNSCC Feature Store Inspection (`data/precomputed_features_hnscc.json`)

- **Path & SHA-256:** [precomputed_features_hnscc.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/precomputed_features_hnscc.json) (`ce99501d7207027511617add8f3c815bc3b4af0f7681ececcd218932657cd41c`)
- **Generator & timestamp:** `build_feature_store/1.0`, `2026-10-16T09:50:48.761041+00:00` (`tumor = "HNSCC"`, `dataset = "GSE164690"`)
- **Completeness summary:** `9` rows (`12` unique gene targets: `CD274`, `CTLA4`, `EGFR`, `ERBB2`, `ERBB3`, `LAG3`, `LGR5`, `MET`, `PDCD1`, `TIGIT`, `TNFRSF9`, `VEGFA`); **`0/9` complete rows**, **`9/9` incomplete rows**, **`9/9` `safety_score = NaN`**, `9/9` have all other `10` features finite, `9/9` declare `provenance.normal_split = "unavailable"`.

| Row | Pair (`target1__target2`) | Selected `leiden` Clusters | Stored `cells_used` | Matched Cells (`hnscc_leiden.h5ad`) | Contributing HN Cases | `CD45+` Cells | `CD45-` Cells | `PBL` Cells (`%`) | `safety_score` |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `EGFR__MET` | `13, 17, 9` | `10,603` | `10,603` (`exact`) | `16` | `1,748` | `8,854` | **`1`** (`0.0094%`) | `NaN` |
| 2 | `ERBB2__ERBB3` | `14, 20, 9` | `9,154` | `9,154` (`exact`) | `12` | `1,693` | `7,461` | `0` (`0.0000%`) | `NaN` |
| 3 | `PDCD1__VEGFA` | `3, 5, 6, 9` | `33,059` | `33,059` (`exact`) | `18` | `27,225` | `5,487` | **`347`** (`1.0496%`) | `NaN` |
| 4 | `CD274__CTLA4` | `13, 16, 3, 5` | `27,739` | `27,739` (`exact`) | `18` | `21,126` | `5,606` | **`1,007`** (`3.6303%`) | `NaN` |
| 5 | `PDCD1__TIGIT` | `3, 5` | `20,991` | `20,991` (`exact`) | `18` | `19,150` | `1,506` | **`335`** (`1.5959%`) | `NaN` |
| 6 | `CTLA4__PDCD1` | `3, 5` | `20,991` | `20,991` (`exact`) | `18` | `19,150` | `1,506` | **`335`** (`1.5959%`) | `NaN` |
| 7 | `CD274__TNFRSF9` | `13, 16, 3, 5` | `27,739` | `27,739` (`exact`) | `18` | `21,126` | `5,606` | **`1,007`** (`3.6303%`) | `NaN` |
| 8 | `EGFR__LGR5` | `13, 17` | `6,077` | `6,077` (`exact`) | `16` | `65` | `6,011` | **`1`** (`0.0165%`) | `NaN` |
| 9 | `LAG3__PDCD1` | `3, 5` | `20,991` | `20,991` (`exact`) | `18` | `19,150` | `1,506` | **`335`** (`1.5959%`) | `NaN` |

Beyond `safety_score = NaN`, legacy rows 1–9 exhibit **three additional provenance blockers** requiring full HNSCC v2 rebuild even after a normal comparator is obtained:
1. `provenance.matrix = "data/processed/hnscc_leiden.h5ad"` holds **unnormalized integer UMI counts** (`1–32,550`; slice integer check `true`, max `670.0`), violating the `log1p(CP10k)` expression scale used in [nsclc_feature_store_v2.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/features/nsclc_v2/nsclc_feature_store_v2.json) and [feature_store.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/processed/hcc_v2/feature_store.json).
2. `provenance.population_column = "leiden"` selects unverified Leiden cluster IDs (`review_required` via `population_annotation_status("HNSCC", "leiden")`).
3. No `filter_applied` excluded blood libraries (`PBL`), so **`8/9` rows** pool peripheral blood leukocytes (notably clusters `16` [`21.44%` PBL], `5` [`2.54%` PBL], `3` [`0.95%` PBL], `6` [`0.16%` PBL], and `17` [`0.04%` PBL]) with tumor-sorted cells without patient-equal weighting.

---

## 3. Scientific Definition, Formula, Inputs, and Provenance of `safety_score`

### 3.1 Source Literature and Exact Code Implementation

In the reference formulation ([paper.txt](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/paper.txt), Zhang et al. 2024, *"Safetybased feature group"*) and [safety.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/feature_engineering/biological_features/safety.py) (`calculate_safety_score`):

$$d_x = \text{expr}_{\text{tumor}}(g_1) - \text{expr}_{\text{normal}}(g_1), \qquad d_y = \text{expr}_{\text{tumor}}(g_2) - \text{expr}_{\text{normal}}(g_2)$$

$$\text{safety\_score} = \begin{cases} 0.0 & \text{if } d_x + d_y = 0, \\ \dfrac{d_x \cdot d_y}{d_x + d_y} & \text{otherwise.} \end{cases}$$

**Intended scientific meaning & direction:**
- Both targets must be expressed at higher levels in tumor tissue than in matched non-malignant/adjacent normal tissue ($d_x > 0, d_y > 0$) to yield a positive harmonic-like tumor-enrichment margin (larger positive score = stronger dual tumor selectivity / lower on-target off-tumor risk, capped toward the smaller margin $\min(d_x, d_y)/2 \dots \min(d_x, d_y)$).
- **Important algebraic boundary condition:** Because the raw unclipped formula computes $d_x d_y / (d_x + d_y)$ directly without clamping negative deltas:
  - When both targets are higher in normal tissue ($d_x < 0, d_y < 0$), $d_x d_y > 0$ and $d_x + d_y < 0$, producing a negative value (reflecting off-tumor enrichment risk).
  - When deltas carry opposite signs ($d_x > 0, d_y < 0$), both the sign and magnitude diverge near $d_x + d_y \to 0$. Thus any cross-study scale bias or missing-comparator shift in $\text{expr}_{\text{normal}}$ can destabilize `safety_score` non-linearly around zero.

### 3.2 Why All 9 HNSCC Rows Are `NaN` vs `NSCLC` and `HCC`

In `calculate_safety_score`, if either $\text{expr}_{\text{normal},1}$ or $\text{expr}_{\text{normal},2}$ is non-finite (`NaN`) or `reference_status != "available"`, the function returns `SafetyScoreResult(value=nan, status="unavailable")`. When [precomputed_features_hnscc.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/precomputed_features_hnscc.json) was built (`build_feature_store/1.0`), no normal split existed (`normal_split = "unavailable"`), leaving all `9/9` values `NaN`.

| Indication | Dataset | Store & Version | Normal Reference Used | Finite `safety_score` Rows | Provenance & Biological Status |
|---|---|---|---|---:|---|
| **NSCLC** | `GSE131907` | [nsclc_feature_store_v2.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/features/nsclc_v2/nsclc_feature_store_v2.json) (`2.0.0`) | `Sample_Origin == "nLung"` (`matched safety proxy only`) | `8 / 8` | Technically complete; **NOT BIOLOGICALLY VALIDATED — HUMAN REVIEW PENDING** (`Task 10D.84`) |
| **HCC** | `GSE156625` | [feature_store.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/processed/hcc_v2/feature_store.json) (`hcc_v2_pipeline/1.0`) | `NormalvsTumor == "N"` per paired patient (`HN1` healthy donor excluded) | `9 / 9` (`126` patient-pair rows) | Technically complete (`log1p(CP10k)`); **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING** |
| **HNSCC** | `GSE164690` | [precomputed_features_hnscc.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/precomputed_features_hnscc.json) (`build_feature_store/1.0`) | `unavailable` (`0` normal tissue libraries) | **`0 / 9`** (`9` `NaN`) | Incomplete feature store + unnormalized counts + `8/9` PBL-contaminated rows; **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING** |

---

## 4. Local HNSCC Metadata, Fractions, and Why `PBL` Cannot Serve as Normal Reference

### 4.1 Complete Reconciliation of `GSE164690` Local Evidence

Inspecting both [hnscc_geo_fraction_manifest.csv](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/hnscc_geo_fraction_manifest.csv) (`SHA-256: 6d02cd6f4c1fd2334c0ab3c0a94ccfd5b42ebf36db7af0f3d6bc549e082435cb`) and [hnscc_leiden.h5ad](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/processed/hnscc_leiden.h5ad):
- **Metadata columns in `hnscc_leiden.h5ad`:** Strictly `obs = ['sample', 'leiden']`. There is **no** `NormalvsTumor`, `Sample_Origin`, anatomical subsite, clinical `HPV` status, or pathology normal-tissue column.
- **Exact library & cell counts across all `51` GSMs / `18` `HN` cases (`0` unmatched cells):**
  - `CD45+`: `18` GSM libraries, **`63,202` cells** (`44.06%`) — FACS-sorted **tumor-infiltrating** immune cells.
  - `CD45-`: `15` GSM libraries (`HN02`, `HN03`, `HN04` lack `CD45-`), **`42,457` cells** (`29.60%`) — FACS-sorted **tumor-site** non-immune compartment (keratinocytes, fibroblasts, endothelium, mural cells, plus documented `14.3%–42.8%` immune/plasma carryover in clusters `0`, `4`, `6`, `18`, and `19`). No CNV/WES malignancy split is annotated, and no adjacent-normal mucosa biopsy exists anywhere in `GSE164690`.
  - `PBL`: `18` GSM libraries, **`37,782` cells** (`26.34%`) — matched **peripheral blood leukocytes**.
  - **Normal head-and-neck mucosal tissue libraries in `GSE164690`:** **`0`**. External NCBI GEO verification confirms that the entire `GSE164690` scRNA-seq study (18 treatment-naive patients across oral cavity, oropharynx, larynx, and hypopharynx; 6 $\text{HPV}^+$ and 12 $\text{HPV}^-$) profiled only tumor `CD45+`, tumor `CD45-`, and matched `PBL`.

### 4.2 Biological, Empirical, and Programmatic Rejection of `PBL`

Peripheral blood leukocytes (`PBL`) circulate in blood (monocytes, NK cells, naive/memory circulating lymphocytes, residual platelets) and are biologically orthogonal to healthy stratified squamous epithelium, salivary/oropharyngeal mucosa, fibroblasts, and vascular beds of head-and-neck organs.

1. **Programmatic guardrail ([provenance.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/feature_engineering/provenance.py)):** `validate_normal_reference_configuration` explicitly restricts `reference_type` to `{"adjacent_tissue", "matched_tissue"}` and raises `ValueError: PBL/peripheral blood cannot be used as a normal head-and-neck tissue reference` whenever `"pbl"`, `"peripheral blood"`, or `"blood"` appears in the normal selector.
2. **Empirical target distortion inside `GSE164690` (`hnscc_leiden.h5ad`, `log1p(CP10k)` read-only diagnostic):**

| Target Gene | `PBL` Mean (`det %`, `n=37,782`) | `CD45+` Mean (`det %`, `n=63,202`) | `CD45-` Mean (`det %`, `n=42,457`) | Scientific Distortion if `PBL` Were Used as Normal Tissue |
|---|---:|---:|---:|---|
| `EGFR` | `0.00000` (`0.00%`) | `0.00279` (`0.40%`) | `0.11329` (`12.92%`) | `PBL` completely omits physiological basal epithelial `EGFR` expression -> falsely inflates $d_x$ (`expr_tumor - 0`) |
| `ERBB2` | `0.02153` (`1.39%`) | `0.01018` (`0.94%`) | `0.10159` (`10.84%`) | Traces trace leukocyte signal rather than normal epithelial safety threshold |
| `ERBB3` | `0.00314` (`0.23%`) | `0.01670` (`1.47%`) | `0.07566` (`8.46%`) | Near-zero blood baseline masks healthy mucosal epithelial expression |
| `LGR5` | `0.00000` (`0.00%`) | `0.00009` (`0.01%`) | `0.01121` (`1.39%`) | `0.00%` `PBL` detection masks healthy mucosal stem-compartment risk |
| `MET` | `0.00018` (`0.02%`) | `0.00212` (`0.23%`) | `0.05523` (`7.20%`) | `0.02%` `PBL` detection yields spurious tumor enrichment over absent epithelial comparator |
| `VEGFA` | `0.02885` (`2.01%`) | `0.08805` (`5.97%`) | `0.15889` (`14.08%`) | Circulating leukocytes do not represent normal vascular/stromal parenchyma |
| `CD274` | `0.00271` (`0.21%`) | `0.03015` (`2.59%`) | `0.02388` (`3.10%`) | Omits IFN-exposed/resident tissue `CD274` in normal mucosa/macrophages |
| `CTLA4` | `0.01860` (`1.39%`) | `0.35605` (`19.29%`) | `0.03900` (`2.09%`) | Compares tumor Tregs against resting peripheral lymphocytes |
| `PDCD1` | `0.00994` (`0.74%`) | `0.17455` (`11.04%`) | `0.02060` (`1.22%`) | Compares TIL exhaustion vs blood T cells, not parenchymal organ safety |
| `TIGIT` | `0.09186` (`5.87%`) | `0.59643` (`30.66%`) | `0.07893` (`4.05%`) | Notice `PBL` (`0.0919`) exceeds `CD45-` (`0.0789`) solely due to blood NK/T cells! |
| `LAG3` | `0.05149` (`3.58%`) | `0.53412` (`26.46%`) | `0.05875` (`3.30%`) | Measures circulating lymphocyte vs TIL delta rather than healthy tissue safety |
| `TNFRSF9` | `0.00799` (`0.53%`) | `0.16633` (`10.21%`) | `0.02631` (`1.88%`) | Reflects unstimulated blood leukocytes rather than non-tumor mucosal resident cells |

---

## 5. Assessment of Cited External Datasets (`GSE103322`, `GSE172577`) and Public Candidates (`GSE181919`)

Repository scan confirms **`0` locally downloaded matrices or annotation files** exist for `GSE103322`, `GSE172577`, or `GSE181919` (`GSE103322` appears in `13` doc files and `GSE172577` in `12` doc files solely as recommended validation literature from Tasks `10D.87`, `95`, `96`, `109`, `110`, `112`).

| Accession | Study & Platform | Cohort Composition | Normal Head-and-Neck Mucosal Tissue? | Suitability for HNSCC `safety_score` |
|---|---|---|---|---|
| **`GSE103322`** | Puram et al., *Cell* 2017; **Smart-seq2** (Illumina NextSeq 500) | `~5,902` single cells from `18` oral cavity SCC patients (`primary tumors` + `matched lymph-node metastases`) | **No dedicated paired-adjacent or healthy normal mucosal biopsies.** Contains CNV-negative intratumoral TME stromal/immune/mucosal cells within resected tumor specimens. | **Unsuitable (`UNSUITABLE_NO_NORMAL_BIOPSY_AND_PLATFORM_MISMATCH`):** Useful for cell-type/TME cross-checking, not as normal mucosal baseline for `GSE164690` (`10x` UMI vs Smart-seq2 scale mismatch; OSCC-only vs `HPV+/HPV-` multisite cohort). |
| **`GSE172577`** | Peng et al., *Oral Oncol* 2021; **10x Genomics** scRNA-seq | `6` primary OSCC tumor biopsies (`GSM5258385`–`GSM5258390` / `SYSMH1`–`SYSMH6`) focusing on $TCF7^+$ TILs & TLS | **No (`0` normal tissue biopsies).** Tumor-only cohort. | **Unsuitable (`UNSUITABLE_TUMOR_ONLY_NO_NORMAL_TISSUE`):** Cannot supply $\text{expr}_{\text{normal}}$; useful only as OSCC immune/TME comparator. |
| **`GSE181919`** | Choi et al., *Nat Commun* 2023; **10x Chromium** scRNA-seq | `37` tissue specimens: **`9` non-tumoral surrounding normal (`NL`)**, `4` leukoplakia (`LP`), `20` primary HNSCC (`CA`), `4` lymph node (`LN`) | **Yes (`9` external `NL` specimens)**, though unpaired to `GSE164690` patients (`HPV+`/`HPV-` multisite distribution). | **Conditional public candidate (`CANDIDATE_REQUIRES_ACQUISITION_HARMONIZATION_AND_APPROVAL`):** Structurally closest public normal-mucosa 10x comparator, **not** drop-in ready—requires local acquisition, SHA-256 verification, cross-study `log1p(CP10k)`/batch harmonization, anatomical subsite matching (e.g., oral mucosa vs tonsil/oropharynx lymphoid tissue), and owner approval. |

---

## 6. Evaluation of Alternative `safety_score` Definitions Under `feature-schema/1.0`

| Alternative Option | Formula / Mechanism | Preserves `FEATURE_ORDER` (`11` features)? | Scientifically Defensible? | Verdict |
|---|---|---:|---:|---|
| **Zero / constant imputation** (`safety_score = 0.0`) | Replace missing `NaN` with `0.0` | No (breaks semantics) | **No** | **`FORBIDDEN`:** `0.0` specifically encodes $d_x + d_y = 0$ or $d_x \cdot d_y = 0$; violates [task_10d_104_pairwise_data_contract.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_104_pairwise_data_contract.md), `pairwise.py`, and `feature_schema.py`. |
| **`PBL` as normal reference** (`expr_normal = PBL`) | Compute `dx*dy/(dx+dy)` with `PBL` | No (corrupts meaning) | **No** | **`FORBIDDEN`:** Blocked by `provenance.py`; conflates peripheral blood absence/expression with normal mucosa safety. |
| **Internal `CD45-` vs `CD45+` or cluster contrast** | Re-purpose `FEATURE_ORDER[5]` as intratumoral contrast | No (semantic drift) | **No** | **`UNAPPROVED_SEMANTIC_DRIFT`:** `CD45-` is unseparated malignant+CAF+endothelial+carryover; does not measure healthy organ toxicity risk; swapping meaning silently into slot `5` corrupts cross-indication training alongside `NSCLC`/`HCC`. |
| **Harmonized external normal mucosa (`GSE181919 NL`)** | Keep `dx*dy/(dx+dy)` with batch/subsite-harmonized `NL` | **Yes** (`feature-schema/1.0`) | Conditional | **`CONDITIONALLY_VIABLE_PENDING_DATA_AND_APPROVAL`:** Preserves canonical contract **only** with verified normal HNSCC dataset, `log1p(CP10k)` parity, batch/subsite sensitivity controls, and scientific/feature-owner sign-off. |
| **Schema v2 without `safety_score` or separate indication model** | Version `feature-schema/2.0` omitting normal subtraction | No (`schema_bump = true`) | Open design question | **`REQUIRES_OWNER_AND_CONTRACT_REDESIGN`:** Blocked under `feature-schema/1.0` (`ml/service/app.py` and `pairwise.py` enforce `11` finite features). Requires formal feature-owner + ML-owner redesign. |

**Conclusion on alternatives:** **No** alternative internal formula is both scientifically defensible and drop-in compatible with `FEATURE_ORDER` today.

---

## 7. Separation of Engineering Readiness vs Biological & Feature Readiness

| Layer | Current State | Evidence |
|---|---|---|
| **Engineering / Guardrail Infrastructure** | **COMPLETE (Fail-Closed)** | `calculate_safety_score` fails closed to `NaN` (`status="unavailable"`); `provenance.py` blocks `PBL`; `ml/data/pairwise.py` and `feature_contract.py` reject `NaN`; `ml/service/app.py` returns `HTTP 422`/`503` (`features_incomplete`); `backend/app/services/ml_service.py` raises `HTTP 503`; `ml/training/readiness.py` Gate `G6` blocks HNSCC training cleanly. |
| **HNSCC Feature Store (`data/precomputed_features_hnscc.json`)** | **BLOCKED (`0/9` usable)** | `9/9` incomplete (`safety_score = NaN`), count-scale (`hnscc_leiden.h5ad`), unvalidated `leiden` IDs, `8/9` rows `PBL`-contaminated. |
| **HNSCC Biological & Label Readiness** | **BLOCKED (`NO-GO`)** | Dataset classification preserved at `PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only` (`HUMAN SCIENTIFIC REVIEW PENDING`), `0` accepted pairwise labels, `NONE_APPROVED` endpoint registry. |

---

## 8. Minimum Data, Validation, and Approval Roadmap to Unblock `safety_score`

Before `HNSCC` can ever carry finite, non-blocked `safety_score` values under `feature-schema/1.0`, **all** of the following minimum gates must pass:

1. **Feature-Owner & Scientific-Owner Policy Decision (Path Choice):**
   - Formally decide between **(Option 1)** qualifying an external non-tumoral head-and-neck mucosal scRNA-seq comparator (such as `GSE181919` `9` `NL` samples or newly ingested paired HNSCC normal mucosa) with explicit cross-study harmonization tolerance, **versus** **(Option 2)** retiring cross-tissue `safety_score` for HNSCC into a new versioned `feature-schema/2.0`.
2. **Data Acquisition & Verification (if pursuing Option 1):**
   - Stage verified raw/processed external `10x` normal head-and-neck mucosal count matrices locally with recorded GEO accession, sample manifest, anatomical subsite (`oral cavity` vs `oropharynx`/`larynx`), HPV metadata, and SHA-256 checksums.
   - Pass cross-study QC and normalization reconciliation (`log1p(CP10k)` on full 33k+ genes matching BSPAI v2 scale) plus sensitivity analysis demonstrating that cross-study batch effects do not flip `sign(d_x)`/`sign(d_y)` relative to biological expectations (e.g., `EGFR`/`ERBB2` baseline in normal squamous epithelium).
3. **Full HNSCC v2 Feature Store Rebuild (Not Patching Legacy `v1`):**
   - Re-run preprocessing from raw counts preserving pan-T/lineage genes omitted in `hnscc.h5ad`, compute `log1p(CP10k)` features rather than raw integer counts, exclude all `37,782` `PBL` cells via explicit `filter_applied`, incorporate qualified cell-type annotations (following external human scientific review), aggregate at patient/case level (`HN01–HN18`, accounting for missing `CD45-` in `HN02–HN04`), and wire approved normal-tissue provenance into `validate_normal_reference_configuration`.
4. **Human Scientific Review & Endpoint Governance:**
   - Complete qualified human scientific review (`docs/task_10d_112_hnscc_human_reviewer_handoff.md`), resolve `GAP-HNSCC-01` through `GAP-HNSCC-11`, register an approved clinical endpoint, and obtain curated pairwise labels (`G1–G10` in [readiness.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/ml/training/readiness.py)).

### Final Three-Part Determination

- **(a) Computable from existing evidence?** **No.** Neither local `GSE164690` artifacts nor cited local docs contain normal head-and-neck mucosal tissue, and `PBL` is scientifically and programmatically invalid.
- **(b) Computable only after additional approved reference data?** **Yes.** Requires local acquisition, QC, `log1p(CP10k)` parity, subsite-aware harmonization of approved normal head-and-neck mucosal tissue (e.g., `GSE181919` `NL` or paired normal mucosa), and full HNSCC v2 store rebuild.
- **(c) Scientifically undefined pending endpoint/feature-owner approval?** **Yes.** Until feature and scientific owners formally authorize cross-study normal subtraction (or define a versioned `feature-schema/2.0` replacement) and complete human scientific review, no mathematically and biologically valid HNSCC `safety_score` definition is approved.
