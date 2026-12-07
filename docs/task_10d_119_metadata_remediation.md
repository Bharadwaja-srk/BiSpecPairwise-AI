# Task 10D.119 — Computational Metadata Remediation

**Document date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Scope:** metadata-only remediation of the pairwise label proposal and HCC coverage provenance  
**Status:** **COMPLETE FOR COMPUTATIONAL METADATA — TRAINING REMAINS BLOCKED**  
**Baseline audit:** [`task_10d_119_pairwise_endpoint_label_eligibility.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_pairwise_endpoint_label_eligibility.md)

> [!IMPORTANT]
> This remediation assigns no label values, promotes no label to `ACCEPTED`, creates no endpoint, assigns no patient identifier, upgrades no provenance status, approves no scientific review, imputes no biological feature, and trains no model. The v1 proposal and every feature store remain byte-for-byte unchanged.

---

## 1. Why this remediation is limited

Task 10D.119 found **0 of 28** proposed labels eligible, **no approved endpoint**, **0 validated comparisons**, and **no external outcome-labeled cohort**. Only changes that do not require scientific judgement were executed here. Everything that requires an endpoint definition, label adjudication, biological validation, or external evidence remains blocked.

---

## 2. Artifacts produced

| Artifact | Purpose | SHA-256 |
|---|---|---|
| `docs/target_universe/curated_label_proposal_v2.json` | Superseding 30-record metadata-remediated proposal | `56ff1ba480639f04daf92b6b6506136068e475c10638fceafb30a50922fa8b82` |
| `docs/task_10d_119_metadata_remediation_changes.csv` | 58-row field/split change manifest | `f2f040af92d42c47462280241376158b0a89620d4852e32c30072936b3d35a74` |
| `docs/task_10d_119_metadata_remediation_checks.json` | Feature-contract, HCC-provenance, leakage, and readiness evidence | `e20e16c62a63adc0871015fb52deba29d01fb0004ca0a6b4559f9f968a30d918` |
| `data/processed/hcc_v2/patient_coverage_provenance_v1_1.json` | Versioned HCC per-pair coverage/exclusion provenance | `3da3f49d48e9d8252b084b3222c87201f1314c34f8379ca4199d5b46c1d5381f` |
| `data/processed/hcc_v2/patient_coverage_by_pair.csv` | Flat HCC coverage table | `92b38164d84f9ae14b8241d2e6ca36273d174b1b8eccaddcac53909b20b98820` |
| `scripts/task_10d_119/remediate_label_metadata.py` | Deterministic v1→v2 generator | — |
| `scripts/task_10d_119/build_hcc_coverage_provenance.py` | Deterministic HCC provenance snapshot | — |
| `scripts/task_10d_119/run_remediation_checks.py` | Re-runs contract, provenance, leakage, readiness checks | — |

**Preserved baseline:** `docs/target_universe/curated_label_proposal_v1.json`  
SHA-256 `6ac5a1f6a5234dbc4ad12db84fc22d259776b1bc25b3e3fa4466e33c5785bcc5` (unchanged).  
**HCC feature store:** `data/processed/hcc_v2/feature_store.json`  
SHA-256 `127aa090079a08041f8538b16ec9e5dbad68a3faab33bf47c19704d9395526ee` (unchanged).

---

## 3. Exact metadata changes

### 3.1 Five source-grounded `study_group_id` additions

Each value already appeared in the record's own `evidence_review.source_identifier`; no identifier was inferred.

| v1 record | Program | Study ID | Basis |
|---|---|---|---|
| 01 | amivantamab | `NCT02609776` | `evidence_review.source_identifier`: `CHRYSALIS NCT02609776` |
| 07 | volrustomig | `NCT05984277` | `evidence_review.source_identifier`: `NCT05984277; AZ update 2026-08-17` |
| 14 | bintrafusp alfa | `NCT03631706` | `evidence_review.source_identifier`: `NCT03631706 INTR@PID Lung 037` |
| 17 | HCC cadonilimab | `NCT04444167` | `evidence_review.source_identifier`: `NCT04444167 COMPASSION-08` |
| 19 | HCC rilvegostomig | `NCT05775159` | `evidence_review.source_identifier`: `NCT05775159 GEMINI-Hepatobiliary` |

The five additions raise `study_group_id` coverage from **16/28** to **21/28** on the pre-split records. After the composite splits, coverage is **24/30**.

Six records still have no `study_group_id`: v2 records 02, 03 (HARMONi-2), 14, 20, 24, and 26. Reasons: the cited source has no study identifier (14 and 20, both opamtistomig), the only identifier is a publication/DOI (03 and 26), or the five-ID scope did not extend to the eNRGy records even though their cited `NCT02912949` is recorded as an `evidence_identifier` (02 and 24). No identifier was invented.

### 3.2 Two exact `evidence_date` values

The only two full ISO dates in the proposal were already present in v1 and were verified, not mutated:

| v1 record | Value | Status |
|---|---|---|
| 07 | `2026-08-17` | Already ISO; preserved |
| 14 | `2021-01-20` | Already ISO; preserved |

All other `evidence_date` fields remain `null`. Partial dates such as `2026-09`, `2024-12`, or `2023-24` were **not** coerced into a false exact date.

### 3.3 `evidence_type` and `evidence_identifier`

- `evidence_type` is populated on **30/30** records from the record's own `evidence_review.evidence_type` classification of the cited source.
- `evidence_identifier` is populated on **28/30** records from identifiers already present in `evidence_review.source_identifier` (NCT, PMID, or DOI).
- Two records remain without an identifier because their cited source has none: v2 records 14 (NSCLC opamtistomig) and 20 (HCC opamtistomig). Both are `REJECTED` and neither identifier was invented.

Identifiers added where the field was previously null:

| v1 record | Identifier | Basis |
|---|---|---|
| 01 | `NCT02609776` | `source_identifier` |
| 02 | `NCT02912949` | `eNRGy NCT02912949` |
| 07 | `NCT05984277` | `source_identifier` |
| 14 | `NCT03631706` | `source_identifier` |
| 17 | `NCT04444167` | `source_identifier` |
| 19 | `NCT05775159` | `source_identifier` |
| 22 | `NCT02912949` | `eNRGy NCT02912949` |
| 24 | `DOI:10.1016/j.isci.2025.113136` | `source_identifier` |

### 3.4 Composite record splits (no labels assigned)

**Record 03 — ivonescimab / `PDCD1__VEGFA`**, split into two single-trial source records:

| Child label ID | Constituent | Evidence type | Identifier | Study group | Label |
|---|---|---|---|---|---|
| `GSE131907-CAND-c7b5e287b73cab7d-HARMONI2` | HARMONi-2 | RCT paper | `PMID:40057343` | null | `null`, `PENDING_REVIEW` |
| `GSE131907-CAND-c7b5e287b73cab7d-HARMONI3` | HARMONi-3 | Registry | `NCT05899608` | `NCT05899608` | `null`, `PENDING_REVIEW` |

**Record 04 — NSCLC KN046 / `CD274__CTLA4`**, split into its two verified phase II studies:

| Child label ID | Constituent | Evidence type | Identifier | Study group | Label |
|---|---|---|---|---|---|
| `GSE131907-CAND-838f710b70365bc9-NCT03838848` | Phase II monotherapy after platinum failure | Peer-reviewed phase II study | `NCT03838848` | `NCT03838848` | `null`, `PENDING_REVIEW` |
| `GSE131907-CAND-838f710b70365bc9-NCT04054531` | Phase II first-line plus chemotherapy | Peer-reviewed phase II study | `NCT04054531` | `NCT04054531` | `null`, `PENDING_REVIEW` |

The two phase II trial-to-publication mappings were verified from the cited PubMed abstracts: PMID `37393762` registers `NCT03838848`; PMID `38508135` registers `NCT04054531`.

The parent record also asserted a phase III initiation (ENREACH-LUNG-01) with an unresolved identifier. That assertion is **excluded** from both children and is **not** created as a candidate record because no cited identifier or source supports it. The exclusion is recorded in each child's `source_metadata.split_context`.

Each split child carries `label_value=null`, `label_status=PENDING_REVIEW`, `provenance_status=UNVERIFIED`, `scientific_review_status=PENDING_REVIEW`, and no endpoint.

### 3.5 HCC patient coverage and exclusion provenance

The HCC v2 feature store already contained per-pair `patients_contributing`, `patients_with_feature_values`, `patients_excluded_for_population_coverage`, and `safety_reference_patients`. This remediation lifted those values into a versioned artifact without touching the store:

- **9/9** pairs carry coverage/exclusion provenance.
- **58** crosswalk specimens map to **15** `patientno` values: 14 tumor patients (`P1–P11`, `P13–P15`) plus the `HN1` reference.
- **43** tumor specimens and **15** normal specimens.
- Per-pair exclusions are explicit (for example, `ERBB2__ERBB3` contributes 7/14 patients and excludes `P4, P6, P7, P10, P11, P13, P14`).
- `values_match_store=true`, `mismatches=[]`; no feature value, feature order, readiness flag, or biological classification was changed.

---

## 4. Re-run checks

### 4.1 Canonical 11-feature contract

| Indication | Store present | Canonical order | Complete pairs | Incomplete pairs | Finite complete vectors | `training_ready` |
|---|---|---|---|---|---|---|
| NSCLC | yes | yes | 8/8 | 0 | 8 | **false** |
| HCC | yes | yes | 9/9 | 0 | 9 | **false** |
| HNSCC | yes | yes | 0/9 | 9 | 0 | **false** |
| PDAC | **no** | n/a | 0 | 0 | 0 | **false** |

The feature contract itself passes: every present store uses the exact canonical 11-feature order, and every complete vector is finite. `training_ready` remains false for scientific/biomarker reasons, not a formatting defect. HNSCC remains incomplete because `safety_score` is missing in all 9 rows; no value was imputed. PDAC still has no feature store.

### 4.2 HCC coverage-provenance comparison

`patient_coverage_provenance_v1_1.json` was compared field-by-field with the source store for all 9 pairs:

- `values_match_store`: **true**
- `mismatches`: **0**
- `feature_values_modified`: **false**

### 4.3 Leakage-safety audit

The multi-axis connected-component audit was run per indication over the 30 candidate records. This is a grouping audit, not a training split; `usable_for_training=false` everywhere because there are zero accepted labels and zero comparisons.

| Indication | Label records | Connected components | Structural split probe | Usable for training |
|---|---|---|---|---|
| NSCLC | 17 | 12 | passes grouping math | **false** |
| HCC | 6 | 5 | passes grouping math | **false** |
| HNSCC | 4 | 2 | insufficient components | **false** |
| PDAC | 3 | 3 | passes grouping math | **false** |

The actual `pairwise_comparisons.csv` still has **0** data rows. The split probe on the real comparison set fails closed: `cannot assign connected components for empty record collection`.

Splitting records 03 and 04 increases the number of explicit duplicate `(indication, target_pair)` groups from 6 to 8, because each split creates two distinct single-study records on the same pair. This is expected and is **not** pseudo-replication duplication: the records are now separate studies, and the leakage component merges them correctly. Grouping remains blocked until the scientific owner resolves the pair-level unit.

### 4.4 Canonical test suite

Relevant ML tests were re-run:

```
tests/ml/labels
tests/ml/test_patient_level_splitting.py
tests/ml/test_nsclc_pairwise_dataset.py
tests/ml/test_stage_rank_isolation.py
tests/ml/test_xgboost_pairwise_pipeline.py
```

Result: **61 passed in 10.88s**. The full `tests/ml` suite also passes: **143 passed in 69.09s** (3 unrelated warnings). Engineering checks pass; they do not create labels or authorization.

### 4.5 Repository readiness

`evaluate_repository_readiness()` still returns:

- `verdict = BLOCKED`
- `training_authorized = false`
- `trained_model_artifacts = []` (`models/` contains only `.gitkeep`)
- G2/G3/G4/G5/G6/G7/G8/G10 remain blocked; G9 is the only engineering pass.

---

## 5. Before/after counts

| Metric | v1 baseline | v2 remediated |
|---|---|---|
| Candidate records | 28 | **30** (2 parents split into 4 children) |
| Accepted labels | 0 | **0** |
| Pending review | 20 | **22** |
| Rejected | 8 | **8** |
| Uncertain | 0 | **0** |
| Non-null `label_value` | 0 | **0** |
| Records with `endpoint_name` | 0 | **0** |
| Provenance-valid records | 0 | **0** |
| Pairwise-eligible records | 0 | **0** |
| Records with `patient_group_id` | 0 | **0** |
| Records with `study_group_id` | 16 | **24** |
| Records with `evidence_type` | 0 | **30** |
| Records with `evidence_identifier` | 16 | **28** |
| Records with exact ISO `evidence_date` | 2 | **2** |
| Approved endpoint | none | **none** (`NONE_APPROVED`) |
| Validated comparisons | 0 | **0** |

The increase in pending records is purely structural: no record changed status, no record gained a label value, and no endpoint was created.

---

## 6. What still requires scientific judgement or new evidence

The remediation deliberately stops at metadata. The following remain blocked:

1. **Endpoint approval (G2)** — one `EndpointDefinition` with population, line, comparator, timepoint, attribution rule, and `approval_reference`.
2. **Label values and adjudication (G3/G4)** — accepted positive and negative outcomes under the identical endpoint; provenance verification; signed review references. Rejected records are exclusions, not negatives.
3. **Prediction unit (G1)** — program-level vs pair-level unit and the combination-regimen attribution rule.
4. **Biological validation (G6)** — NSCLC not biologically validated; HCC `review_required` and phase-rank tie; HNSCC missing `safety_score`; PDAC out of biological scope.
5. **Group metadata (G7)** — 30/30 `patient_group_id` null; six `study_group_id` gaps; explicit duplicate pair groups.
6. **External cohort (G8)** — no independent outcome-labeled cohort is staged.
7. **Authorization (G10)** — no written scientific-owner sign-off.

The earliest defensible training-readiness decision therefore remains:

> **NO-GO. Re-open only after a scoped G1–G4 package for one indication is completed and independently reviewed, and only if G6, G8, and G10 can also pass.**

---

## 7. Reproduce

```powershell
$env:PYTHONPATH='.'
python scripts\task_10d_119\remediate_label_metadata.py
python scripts\task_10d_119\build_hcc_coverage_provenance.py
python scripts\task_10d_119\run_remediation_checks.py
python -m pytest tests/ml/labels tests/ml/test_patient_level_splitting.py `
  tests/ml/test_nsclc_pairwise_dataset.py tests/ml/test_stage_rank_isolation.py `
  tests/ml/test_xgboost_pairwise_pipeline.py -q
```

No commit, push, reset, or discard was performed. Existing worktree changes were preserved.
