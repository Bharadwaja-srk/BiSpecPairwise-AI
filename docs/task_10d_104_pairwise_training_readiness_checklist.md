# Task 10D.104 — Pairwise Training Readiness Checklist

**Assessment date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Overall Readiness Verdict:** **NO-GO — NOT READY FOR SUPERVISED PAIRWISE TRAINING**  
**Preserved Audit Finding ([Task 10D.88A](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md)):** **Zero (`0`) accepted pairwise labels** and **zero (`0`) validated pairwise comparisons**.

> [!CAUTION]
> **Training remains strictly blocked.** No model has been fitted (`models/` contains only `.gitkeep`), no synthetic labels exist, and legacy `stage_rank` fitting is prohibited. Every blocking gate below must move from `BLOCKED` / `NOT MET` to `PASS` with auditable artifacts before a training task can be authorized.

---

## 1. Master Training-Readiness Gates

| Gate ID | Readiness Gate | Current Status | Evidence Observed in Repository | Required Evidence to Pass |
|---|---|---|---|---|
| **G1** | **Prediction Unit & Claim Definition** | **BLOCKED** | Candidate rows in `clinical_program_evidence.csv` are `(program, indication)` records while feature stores are `(target_pair, indication)` summaries; no approved unit-mapping rule (`Task 10D.38`). | Written scientific-owner specification of prediction unit (`(program, indication)` vs `(target_pair, indication)`), combination-regimen attribution rule, and exact deployment claim. |
| **G2** | **Scientifically Approved Common Endpoint (`EndpointDefinition`)** | **BLOCKED** | `curated_label_proposal_v1.json` records `scientific_endpoint_registry = NONE_APPROVED`; `data/training/nsclc_v2_3/endpoint_assessment.json` records `NO_DEFENSIBLE_PAIRWISE_ENDPOINT`. | Versioned `EndpointDefinition` with `scientifically_approved=True`, non-empty `approval_reference`, operational scale, comparator, population, line, and timepoint rules. |
| **G3** | **Positive, Negative, Tie & Inconclusive Label Curation** | **BLOCKED** | `curated_label_proposal_v1.json` has `28` candidate records: **`0` `ACCEPTED`**, `20` `PENDING_REVIEW`, `8` `REJECTED`, `0` `UNCERTAIN`, `28/28` `label_value=null`. Zero verified negative pairwise outcomes exist. | Curated `ACCEPTED` positive and `ACCEPTED` negative outcome labels under G2 (never coercing missing/excluded rows to negative), with ties retained as `EQUAL`/`UNCERTAIN` and unresolved cases kept non-trainable. |
| **G4** | **Label Provenance & Scientific Review Validation** | **BLOCKED** | `0/28` pass `ml/labels/provenance.py` (`provenance_status=UNVERIFIED` 28/28; `scientific_review_status=PENDING_REVIEW` 28/28; missing `evidence_identifier` 12/28; non-ISO/missing `evidence_date` 26/28). | `provenance_valid == eligible_for_pairwise == N_accepted` via `validate_label_provenance`, full ISO `YYYY-MM-DD` dates, primary source IDs, zero conflicts, and `APPROVED` review references. |
| **G5** | **Validated Non-Tied Pairwise Comparisons** | **BLOCKED** | `data/training/nsclc_v2_3/pairwise_comparisons.csv` has **`0` rows**; 5 diagnostic in-memory comparisons failed `ml/labels/comparisons.py` (`PENDING_REVIEW`, 6 blocking issues each). | Non-empty `PairwiseComparisonRecord` table passing `validate_pairwise_comparison` and `validate_comparison_collection`, with explicit directions (`A_GREATER_THAN_B` / `A_LESS_THAN_B`), zero duplicates, and sufficient independent comparison groups per indication. |
| **G6** | **Complete & Validated Indication-Matched Feature Stores** | **BLOCKED** | **NSCLC:** 8 pairs complete numerically (`tLung` TME), but biological validation `NOT BIOLOGICALLY VALIDATED` ([Task 10D.84](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_84_nsclc_final_biological_validation_decision.md)). **HCC:** 9 rows numeric, but `review_required` / `training_readiness=blocked`. **HNSCC:** 9/9 missing `safety_score` (`NaN`). **PDAC:** no feature store. KEGG GMT omits 11/64 draft universe genes. | Every eligible target pair has a finite 11-feature vector matching `FEATURE_ORDER`, verified non-PBL tissue safety reference, resolved expression scale/population provenance, and approved target universe (64-symbol draft universe currently `scientifically_approved=False`). |
| **G7** | **Independence Metadata & Connected-Component Leakage Audit** | **BLOCKED** | `patient_group_id` is `null` in `28/28` proposal records; `study_group_id` missing in `12/28`; `6` `(indication, target_pair)` duplicates; shared URLs across indications; `audit_independence` reports `ready_for_independent_evaluation=False`. | Complete `study_group_id`, `patient_group_id` (where applicable), and source IDs; connected-component grouping across pair/program/study/patient/source/comparison edges; `audit_independence` passes with `0` issues and `0` train/test overlaps. |
| **G8** | **Leakage-Safe Splits & Independent External Evaluation Cohort** | **BLOCKED** | `0` external outcome-labeled evaluation cohorts exist in the repository. `ml/data/pairwise.py:group_split` currently groups only on `canonical_pair_id` (insufficient for multi-axis leakage). | Pre-designated external outcome-labeled test cohort with zero overlap against training groups; updated connected-component CV splitter verified with inner-fold `reference` recomputation and non-degenerate folds. |
| **G9** | **Training Pipeline Contract Refactor & Reproducibility** | **PARTIALLY MET (INFRASTRUCTURE ONLY)** | Strict validators (`ml/labels/`), `validate_feature_matrix`, `_clean`, `ml/config.py`, and fail-closed `ml/service/app.py` (`503`) exist. However, `ml/training/train_pairwise.py` still expects `df["stage_rank"]`, and `train_xgboost.py` defaults to `max_depth=10` without small-$N$ regularization checks. | Update training entrypoint to consume validated `PairwiseComparisonRecord` + `EndpointDefinition` (remove `stage_rank` training dependency), enforce connected-component splits, pin model/data SHA-256 hashes, and pass automated unit/contract tests. |
| **G10** | **Scientific Owner Training Authorization & Serving Gate** | **BLOCKED** | `ml/service/app.py` fails closed for all 4 indications (`503`); `models/` contains only `.gitkeep`. | Written scientific-owner sign-off confirming G1–G9 passed on audited artifacts prior to running model fitting; separate post-training calibration/review gate before enabling serving. |

---

## 2. Per-Indication Readiness Breakdown

Current biological validation decisions and dataset boundaries are preserved without modification:

| Indication (GEO) | Preserved Biological Validation Status | Feature-Store State | Label / Comparison State | Indication-Specific Blockers |
|---|---|---|---|---|
| **NSCLC (`GSE131907`)** | `NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED`; `HUMAN SCIENTIFIC REVIEW PENDING` ([Task 10D.84](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_84_nsclc_final_biological_validation_decision.md), [Task 10D.98](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md)) | `nsclc_feature_store_v2.json`: 8 pair rows × 11 finite fields (11 tumor / 10 paired normal patients, `tLung` TME); `training_ready=false`, `clinical_labels_attached=false`. | `curated_label_proposal_v1.json`: 15 candidates (`0` accepted, `10` pending, `5` rejected). `nsclc_v2_3/pairwise_comparisons.csv`: **`0` rows** (`NO_DEFENSIBLE_PAIRWISE_ENDPOINT`). | G1–G5 (no approved endpoint/labels/comparisons); G6 (`tLung` TME vs malignant specificity, only 8 pairs from 11 tumor patients, biological validation incomplete); G7–G8 (duplicate pair programs, no external outcome cohort). |
| **HCC (`GSE156625`)** | `PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING` ([Task 10D.76](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_76_hcc_final_biological_validation_decision.md), [Task 10D.103](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_103_hcc_human_review_readiness_report.md)) | `hcc_v2/feature_store.json`: 9 pair rows × 11 numeric fields, 10 patient-pair exclusions; `feature_readiness=review_required`, `training_readiness=blocked`. | `curated_label_proposal_v1.json`: 6 candidates (`0` accepted, `4` pending, `2` rejected). Two eligible combination studies (`KN046+lenvatinib`, `cadonilimab+lenvatinib`) tied at legacy phase rank 2 -> **`0` contrasts**. | G1–G5 (no common endpoint, tie at phase 2, unattributed combination partners); G6 (`louvain` population provenance `review_required`, pending human review); G7–G8 (only 2 pair groups, no external outcome cohort). |
| **HNSCC (`GSE164690`)** | `PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only`; `HUMAN SCIENTIFIC REVIEW PENDING` ([Task 10D.87](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_87_hnscc_initial_biological_validation_report.md), [Task 10D.96](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_96_hnscc_human_review_package_independent_audit.md)) | `precomputed_features_hnscc.json`: 9/9 rows incomplete (`safety_score = NaN` in all 9); unresolved count/log scale & PBL/CD45 fraction provenance. | `curated_label_proposal_v1.json`: 4 candidates (`0` accepted, `4` pending). Same-pair phase mismatch (`volrustomig` Ph3 vs Ph2) + equal-rank pair (`petosemtamab` LiGeR-HN1/HN2) -> **`0` valid comparisons**. | G1–G5 (0 accepted labels, same-pair conflict, missing outcomes); G6 (`safety_score` missing everywhere, no normal head-and-neck reference, PBL contamination, `LGR5` unverified in expression store); G7–G8 (only 2 pair groups). |
| **PDAC (`GSE205013`)** | Biological/scientific validation **out of scope** (Task 10D.66 `validated_computational` clustering only; `pdac_200k.h5ad` HVG checkpoint). | **No feature store** (`data/precomputed_features_pdac.json` absent; no staged normal-pancreas reference; `pdac_200k.h5ad` only retains 2,000 HVGs). | `curated_label_proposal_v1.json`: 3 candidates (`0` accepted, `2` pending, `1` retrospective rejected). **`0` feature-attached comparisons**. | G1–G10 all blocked; lacks validated feature store, full-gene target coverage, normal pancreas comparator, comparable endpoints, and independent outcome cohort. |

---

## 3. Pre-Training Verification Checklist

All gates below are **required** before launching any training experiment. Items checked `[x]` denote existing reusable software checks only; all data, governance, and evaluation items remain unchecked `[ ]` (`BLOCKED`).

### A. Governance, Endpoint & Label Readiness
- [ ] **A1.** Scientific owner approves prediction unit, regimen-attribution policy, and target-pair transfer rules (`G1`).
- [ ] **A2.** `EndpointDefinition` entry registered with `scientifically_approved=True` and `approval_reference` (`G2`).
- [ ] **A3.** Versioned label dataset includes genuine **positive** and **negative** `ACCEPTED` outcomes under the identical approved endpoint, with **ties** recorded as `EQUAL`/`UNCERTAIN` and **inconclusive** cases excluded (`G3`).
- [ ] **A4.** `validate_label_provenance` passes on 100% of training/evaluation labels (`provenance_valid == eligible_for_pairwise == len(accepted_labels)`), with full ISO `YYYY-MM-DD` dates and zero `EXPRESSION_DERIVED` labels (`G4`).
- [ ] **A5.** Target universe (`target_universe_draft_v3.csv`) moves from `scientifically_approved=False` to approved scope for every modeled target symbol.

### B. Comparison, Feature & Leakage Readiness
- [ ] **B1.** `validate_pairwise_comparison` and `validate_comparison_collection` pass with `0` issues and $>0$ non-tied `ACCEPTED` comparisons per modeled indication (`G5`).
- [ ] **B2.** Target-indication feature store has `training_ready` feature provenance (finite 11-feature vectors in exact `FEATURE_ORDER`, verified expression scale, non-PBL tissue normal comparator, and resolved biological validation) (`G6`).
- [ ] **B3.** `study_group_id` and `patient_group_id` (where applicable) are populated; connected-component graph across `target_pair`, `program_id`, `study_group_id`, `patient_group_id`, `evidence_source`, and `comparison_id` is constructed (`G7`).
- [ ] **B4.** `ml/labels/independence.py:audit_independence` passes (`ready_for_independent_evaluation == True`, `0` train/test overlaps) on the final partition plan (`G7`, `G8`).
- [ ] **B5.** Independent, externally sourced outcome-labeled test cohort is staged and locked prior to fitting (`G8`).

### C. Software, Pipeline & Reproducibility Readiness
- [x] **C1.** Canonical 11-feature schema and strict finiteness validators exist (`feature_engineering/feature_schema.py`, `ml/data/pairwise.py:validate_feature_matrix`, `ml/training/baselines.py:_clean`).
- [x] **C2.** Strict label, provenance, comparison, and independence validators exist (`ml/labels/{schema,provenance,comparisons,independence}.py`).
- [x] **C3.** Fail-closed serving guard exists (`ml/service/app.py:_require_indication_ready` returns `503` when blocked or unbundled).
- [ ] **C4.** `ml/training/train_pairwise.py` and `ml/data/pairwise.py` refactored to ingest validated `EndpointDefinition` + `PairwiseComparisonRecord` inputs rather than legacy `stage_rank`, and `group_split` upgraded to multi-axis connected-component grouping (`G9`).
- [ ] **C5.** Small-$N$ hyperparameter regularization and inner-fold `reference` recomputation verified by automated tests (`G9`).
- [ ] **C6.** Written scientific-owner authorization issued to run a scoped baseline training experiment (`G10`).

---

## 4. Summary of Active Blockers

1. **Data-availability blocker (primary):** `0` accepted pairwise labels and `0` validated pairwise comparisons exist across all four indications ([Task 10D.88A](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md)).
2. **Endpoint-definition blocker:** `NO_DEFENSIBLE_PAIRWISE_ENDPOINT`; heterogeneous approvals, ongoing Phase III protocols, combination studies, and futility stops cannot be equated to a common ordinal efficacy scale without scientific-owner protocol approval.
3. **Negative-contrast & sample-size blocker:** Even the legacy raw curation table spans only 8–9 unique in-scope pairs dominated by checkpoint pairs (`PDCD1`/`CD274`) with zero verified multi-program negative comparisons and zero external validation records.
4. **Feature-store & biological-validation blockers:** HNSCC misses `safety_score` on 9/9 rows; PDAC lacks a feature store; HCC v2 is `review_required` (`training_readiness=blocked`); NSCLC remains `NOT BIOLOGICALLY VALIDATED` with human review pending.
5. **Splitting-implementation blocker:** Pair-only `group_split` in `ml/data/pairwise.py` must be replaced by connected-component grouping over `study_group_id`, `patient_group_id`, `program_id`, `evidence_source`, and `comparison_id` before any future split is defensible.
