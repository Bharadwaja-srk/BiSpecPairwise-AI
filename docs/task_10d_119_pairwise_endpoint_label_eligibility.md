# Task 10D.119 — Pairwise Endpoint and Label Eligibility Resolution

**Document date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Status:** **NO-GO — 0 OF 28 LABELS ELIGIBLE — NO APPROVED ENDPOINT — NO DEFENSIBLE PAIRWISE TRAINING YET**  
**Evidence cutoff:** 2026-12-06 (curated proposal) / 2026-12-07 (repository state)  
**Companion artifacts:**
- [`task_10d_119_pairwise_label_eligibility_matrix.csv`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_pairwise_label_eligibility_matrix.csv) — 28-record evidence matrix
- [`task_10d_119_training_blocker_resolution_plan.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_training_blocker_resolution_plan.md) — prioritized plan
- [`task_10d_119_metadata_remediation.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_metadata_remediation.md) — computational metadata remediation and re-run checks

> [!NOTE]
> This document remains the v1 audit baseline. A metadata-only remediation was subsequently completed in [`curated_label_proposal_v2.json`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/target_universe/curated_label_proposal_v2.json) (30 records: 0 accepted, 22 pending, 8 rejected). The remediation adds cited identifiers/types, preserves the two exact dates, splits composite records 03 and 04, and records HCC coverage provenance. It assigns no labels and does not change the NO-GO decision.

> [!IMPORTANT]
> This audit creates no labels, promotes no pending/rejected record, invents no identifiers or endpoints, imputes no biological value, and trains no model. The existing proposal, feature stores, dataset classifications, and source files are unchanged.

---

## 1. Executive Answer

| Question | Answer |
|---|---|
| Eligible label records | **0** |
| Not eligible (all records) | **28** |
| — Pending review | **20** |
| — Rejected | **8** |
| — Uncertain | **0** |
| Accepted positive labels | **0** |
| Accepted negative labels | **0** |
| Non-null `label_value` | **0** |
| Provenance-valid records | **0** |
| Pairwise-eligible records | **0** |
| Approved scientific endpoint | **No** — `scientific_endpoint_registry=NONE_APPROVED`; `endpoint_assessment.json` = `NO_DEFENSIBLE_PAIRWISE_ENDPOINT` |
| Validated pairwise comparisons | **0 rows** |
| Independent external outcome-labeled cohort | **None found** |
| Real XGBoost model trained | **No** (`models/` contains only `.gitkeep`) |
| Earliest defensible training decision | **Remain NO-GO.** A scoped training decision cannot be reconsidered until G1–G4 are resolved for one indication and G6/G8/G10 are also satisfied. Engineering alone does not unlock training. |

### Per-indication status

| Indication | Records | Pending | Rejected | Feature store | Biological status |
|---|---|---|---|---|---|
| NSCLC (`GSE131907`) | 15 | 10 | 5 | 8 rows × 11 finite features; `training_ready=false` | **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING** |
| HCC (`GSE156625`) | 6 | 4 | 2 | 9 rows × 11 finite features; `feature_readiness=review_required`, `training_readiness=blocked` | **PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING** |
| HNSCC (`GSE164690`) | 4 | 4 | 0 | 9 rows, **0 complete** (`safety_score` missing in all 9) | **PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE ONLY — HUMAN REVIEW PENDING** |
| PDAC (`GSE205013`) | 3 | 2 | 1 | **No feature store** | **Computationally validated only; biological validation out of scope** |

---

## 2. Inputs Inspected

| Artifact | Finding |
|---|---|
| `curated_label_proposal_v1.json` | `status=PROPOSAL_ONLY_NO_ACCEPTED_LABELS`; 28 candidates; **0 accepted**; `scientific_endpoint_registry=NONE_APPROVED`; all `label_value=null`; SHA-256 `6ac5a1f6a5234dbc4ad12db84fc22d259776b1bc25b3e3fa4466e33c5785bcc5` |
| `data/training/nsclc_v2_3/endpoint_assessment.json` | `decision=NO_DEFENSIBLE_PAIRWISE_ENDPOINT`; phase is descriptive program-level maturity, disposition is not ordinal, efficacy is not harmonized, binary success unsupported |
| `data/training/nsclc_v2_3/pairwise_comparisons.csv` | Header only; **0 data rows** |
| `data/training/nsclc_v2_3/dataset_schema.json` | `row_count=0`, `empty_reason=NO_DEFENSIBLE_PAIRWISE_ENDPOINT`, `valid_unequal_label_comparisons=0`, `grouped_folds_feasible=false` |
| `data/training/nsclc_v2_3/clinical_program_evidence.csv` | 15 NSCLC program records; all `endpoint_review=not_comparable_for_pairwise_labeling`; 10 source-eligible, 5 source-ineligible |
| `docs/task_10d_18_nsclc_estimand_endpoint_decision.md` | No common efficacy endpoint can be formed; `stage_rank` mixes phase and disposition; no pairwise comparison approved |
| `docs/task_10d_104_pairwise_data_contract.md` | Requires approved `EndpointDefinition`, accepted positive and negative labels, full ISO dates, verified provenance, approved review, and multi-axis leakage-safe splits |
| `docs/task_10d_116_xgboost_pipeline_audit_and_readiness.md` | G1–G8/G10 blocked; only engineering gate G9 passed; no model trained |
| NSCLC/HCC/HNSCC feature stores | 11-feature order canonical; completeness and readiness differ (Section 7) |

---

## 3. Individual Audit of All 28 Proposed Labels

Legend for missing provenance: **type** = `evidence_type`; **id** = `evidence_identifier`; **endpoint** = `endpoint_name`; **def** = `endpoint_definition`; **date** = `evidence_date`.  
All 28 additionally have `provenance_status=UNVERIFIED`, `scientific_review_status=PENDING_REVIEW`, `label_value=null`, `patient_group_id=null`, and no approved endpoint. Only records 07 and 14 carry an ISO-valid `evidence_date`.

| # | Ind | Pair | Program | Status | Available outcome evidence | Missing provenance | Tier / route |
|---|---|---|---|---|---|---|---|
| 01 | NSCLC | EGFR__MET | amivantamab | PENDING | FDA approval in EGFR exon20ins; CHRYSALIS; narrow subgroup | type, id, endpoint, def, date | **A** outcome-bearing |
| 02 | NSCLC | ERBB2__ERBB3 | zenocutuzumab | PENDING | FDA accelerated approval / NEJM ORR/DOR; NRG1 fusion | type, id, endpoint, def, date | **A** outcome-bearing |
| 03 | NSCLC | PDCD1__VEGFA | ivonescimab | PENDING | HARMONi-2 RCT, but row merges HARMONi-2/3 | type, id, endpoint, def, date | **C** composite source |
| 04 | NSCLC | CD274__CTLA4 | KN046 | PENDING | Phase II outcomes; Phase III source absent; studies conflated | type, id, endpoint, def, date | **C** composite source |
| 05 | NSCLC | PDCD1__TIGIT | rilvegostomig (Lung02) | PENDING | Registry only; maturity, no outcome | type, endpoint, def, date | **B** maturity-only |
| 06 | NSCLC | PDCD1__TIGIT | rilvegostomig (Lung03) | PENDING | Registry only; no outcome; same pair as 05 | type, endpoint, def, date | **B** maturity-only |
| 07 | NSCLC | CTLA4__PDCD1 | volrustomig | PENDING | Phase III futility/disposition, not efficacy | type, id, endpoint, def | **B** disposition-only |
| 08 | NSCLC | CD274__TNFRSF9 | acasunlimab | PENDING | Registry only; no outcome | type, endpoint, def, date | **B** maturity-only |
| 09 | NSCLC | CD274__TGFB1 | SHR-1701 | REJECTED | Registry; PD-L1/TGF-beta trap, pair mismatch | type, endpoint, def, date | **R** rejected |
| 10 | NSCLC | IL2__PDCD1 | IBI363 | REJECTED | PD-1/IL-2 fusion; no outcome | type, endpoint, def, date | **R** rejected |
| 11 | NSCLC | CD3E__CEACAM5 | cibisatamab | REJECTED | NSCLC-specific outcome unverified | type, endpoint, def, date | **R** rejected |
| 12 | NSCLC | CD274__TNFRSF9 | opamtistomig | REJECTED | Single press release; no outcome | type, id, endpoint, def, date | **R** rejected |
| 13 | NSCLC | LAG3__PDCD1 | tobemstomig | PENDING | First-in-human; partial cohort mapping | type, endpoint, def, date | **A** outcome-bearing (partial) |
| 14 | NSCLC | CD274__TGFB-PATHWAY | bintrafusp alfa | REJECTED | Registry; TGF-beta trap, pair mismatch | type, id, endpoint, def | **R** rejected |
| 15 | NSCLC | CTLA4__PDCD1 | cadonilimab+anlotinib | PENDING | ORR; single-arm combination; attribution confounded | type, endpoint, def, date | **A** outcome-bearing |
| 16 | HCC | CD274__CTLA4 | KN046 | PENDING | 55-patient outcomes; single-arm; no harmonized endpoint | type, endpoint, def, date | **A** outcome-bearing |
| 17 | HCC | CTLA4__PDCD1 | cadonilimab | PENDING | Outcomes reported; different endpoint/regimen from 16 | type, id, endpoint, def, date | **A** outcome-bearing |
| 18 | HCC | CD274__TNFRSF9 | opamtistomig | REJECTED | Single press release; no independent evidence | type, id, endpoint, def, date | **R** rejected |
| 19 | HCC | PDCD1__TIGIT | rilvegostomig | PENDING | Registry/appendix only; no result | type, id, endpoint, def, date | **B** maturity-only |
| 20 | HCC | IL2__PDCD1 | unnamed PD-1/IL-2 | REJECTED | Registry; product identity incomplete | type, endpoint, def, date | **R** rejected |
| 21 | HCC | CTLA4__PDCD1 | cadonilimab | PENDING | Registry only; phase/date absent | type, endpoint, def, date | **B** maturity-only |
| 22 | PDAC | ERBB2__ERBB3 | zenocutuzumab | PENDING | NEJM/FDA outcomes; single-arm subgroup | type, id, endpoint, def, date | **D** out of biological scope |
| 23 | PDAC | CD274__CTLA4 | KN046 | PENDING | Trial-in-progress; no outcome | type, endpoint, def, date | **D** out of biological scope |
| 24 | PDAC | CTLA4__PDCD1 | cadonilimab | REJECTED | Retrospective; confounded assignment | type, id, endpoint, def, date | **R** rejected |
| 25 | HNSCC | CTLA4__PDCD1 | volrustomig | PENDING | Registry; maturity only; post-cCRT setting | type, endpoint, def, date | **B** maturity-only |
| 26 | HNSCC | CTLA4__PDCD1 | volrustomig | PENDING | Interim outcomes; peripheral-blood PD only | type, endpoint, def, date | **A** outcome-bearing (interim) |
| 27 | HNSCC | EGFR__LGR5 | petosemtamab | PENDING | Registry; mechanism unverified; LGR5 absent from store | type, endpoint, def, date | **B** maturity-only |
| 28 | HNSCC | EGFR__LGR5 | petosemtamab | PENDING | Registry only; no outcome; same pair as 27 | type, endpoint, def, date | **B** maturity-only |

### Why no record is eligible

Every record fails the same four structural requirements, and some fail an additional construct/source requirement:

1. **No approved endpoint** (`endpoint_name`, `endpoint_definition` null; registry `NONE_APPROVED`).
2. **No label value** (28/28 null), so no positive or negative comparison can be formed.
3. **No verified provenance** (`provenance_status=UNVERIFIED` 28/28; `evidence_type` missing 28/28; `evidence_identifier` missing 12/28; `evidence_date` invalid/missing 26/28).
4. **No approved scientific review** (`scientific_review_status=PENDING_REVIEW` 28/28, `scientific_review_reference` null).
5. **Rejected records additionally** have incompatible construct/pair semantics (09, 10, 14, 20), insufficient source independence (12, 18), unverified indication-specific evidence (11), or non-prospective/confounded design (24).

Tier counts: **A = 7, B = 9, C = 2, D = 2, R = 8** (total 28).

---

## 4. Is Any Defensible Scientific Prediction Endpoint Available?

**No.** There is no populated endpoint registry; `scientific_endpoint_registry` is the literal string `NONE_APPROVED`, and `endpoint_assessment.json` records `NO_DEFENSIBLE_PAIRWISE_ENDPOINT`.

The existing evidence cannot define a common pairwise endpoint because:

- **Phase maturity is not efficacy.** It describes program development stage at a cutoff; it mixes programs that share a target pair and cannot be attached to a pair without pseudo-replication.
- **Disposition is not ordinal.** Futility, termination, or portfolio decisions may reflect many causes and must not be converted to a lower phase or a negative efficacy label.
- **Efficacy is not harmonized.** The records lack a common comparator, endpoint definition, population/line, timepoint, regimen attribution, and verified results source. Single-arm ORR in a biomarker subgroup is not comparable to a randomized PFS/OS result.
- **Binary success is unsupported.** No common prespecified success criterion exists across programs.
- **Combination attribution is unresolved.** Records 15, 16, and 17 use combination regimens (e.g., cadonilimab + anlotinib, KN046 + lenvatinib), so the bispecific's contribution is not separable without a prespecified attribution rule and comparator.
- **The only potentially negative signal (futility, record 07) is not a verified primary-endpoint failure.** Using it as a negative label would require the prespecified primary efficacy endpoint, analysis population, and comparator.

A future endpoint could be defined **only by qualified scientific owners**. A plausible starting template (not approved, not created here) would specify for one indication: endpoint name and scale, directionality, eligible population and line, biomarker restriction, acceptable comparator, timepoint/follow-up cutoff, monotherapy vs combination attribution rule, and censoring/missing-result handling. Until then, no label value is defensible.

---

## 5. Which Candidates Could Be Submitted for Qualified Scientific-Owner Review

Submission for review is not acceptance. The 20 pending records are grouped by what a reviewer could actually evaluate.

### Tier A — outcome-bearing; endpoint harmonization and extraction required (7)

| Records | Programs | What review would need |
|---|---|---|
| 01 | amivantamab | Approve an EGFR exon20ins endpoint; extract ORR/OS/PFS with line, comparator and timepoint from the approval basis; record BLA ID and full ISO date; verify CHRYSALIS NCT02609776 |
| 02 | zenocutuzumab | Approve an NRG1-fusion endpoint; extract ORR/DOR with line/comparator/timepoint; record FDA BLA 761352 and full ISO date; verify eNRGy trial ID |
| 13 | tobemstomig/sabestomig | Extract candidate-specific outcomes with population/line/regimen; verify alias; approve endpoint |
| 15 | cadonilimab+anlotinib | Approve a combination-attribution rule; extract ORR with population/line/comparator; single-arm limitation |
| 16 | HCC KN046 | Harmonize an HCC endpoint; define combination attribution; extract 55-patient outcomes with population/line |
| 17 | HCC cadonilimab | Harmonize endpoint/regimen with KN046; confirm full ISO date and primary source |
| 26 | HNSCC volrustomig | Extract interim/final efficacy with endpoint, population and line; keep distinct from NCT06129864; peripheral-blood PD is not tumor efficacy |

### Tier B — maturity/disposition/registry only; no efficacy outcome (9)

Records 05, 06, 07, 08, 19, 21, 25, 27, 28. These can be reviewed only for a **separate program-level maturity/disposition analysis**. They cannot support pairwise efficacy training. For each, a reviewer would need actual efficacy results from the named trial, or an explicit decision to keep the record out of efficacy modeling. Record 07 additionally requires that futility not be converted to an efficacy rank unless a prespecified primary-endpoint failure is documented.

### Tier C — composite/ambiguous source; split before review (2)

- **03 (ivonescimab):** split HARMONi-2 and HARMONi-3 into separate records with distinct NCT IDs, populations, endpoints, and dates.
- **04 (NSCLC KN046):** separate the phase II and phase III studies/cohorts; obtain the phase III primary result.

### Tier D — PDAC out of biological scope (2)

Records 22 and 23. Do not submit under the current scope. A PDAC submission would require an explicit scope change, a PDAC feature store, an approved endpoint, and qualified review. PDAC remains computationally validated only.

### Tier R — rejected; not submittable without remediation (8)

Records 09, 10, 11, 12, 14, 18, 20, 24. Rejection is **not** a negative clinical outcome and must not be used as label `0`. Re-opening requires correcting the construct/target-pair semantics (09, 10, 14, 20), obtaining independent primary evidence (12, 18), verifying an indication-specific outcome (11), or using a prospective unbiased design (24).

---

## 6. Resolution of Missing `patient_group_id` and `study_group_id`

### Patient group IDs

**0 of 28 can be verified; all 28 remain null.**

The label records are **clinical program/trial evidence**, while the available patient identifiers are **expression-cohort patients** (e.g., NSCLC P0006–P0034; HCC P1–P15; HNSCC HN01–HN18). No verified subject-level linkage exists between a trial program and an expression-cohort patient. Assigning one would fabricate provenance and create false leakage grouping. The only verified patient-level structures remain at the feature-store level:

- NSCLC: `docs/task_10d_114_nsclc_patient_crosswalk.csv` (58 samples → 44 patients) and `data/processed/nsclc_v2/specimen_patient_crosswalk.csv` (22 specimens → 12 people in the v2 subset).
- HCC: `data/processed/hcc_v2/sample_patient_crosswalk.csv` (58 specimens → 14 tumor patients P1–P11, P13–P15, plus HN1 reference).
- HNSCC: `data/hnscc_geo_fraction_manifest.csv` (18 HN cases across 51 libraries).
- PDAC: out of scope.

### Study group IDs

**12 of 28 are missing.** Five have a source-grounded NCT candidate that could be recorded in a versioned proposal update, but **none was written into the source file by this audit**:

| # | Program | Candidate study ID | Basis in the proposal |
|---|---|---|---|
| 01 | amivantamab | `NCT02609776` | `evidence_review.source_identifier` (CHRYSALIS) |
| 07 | volrustomig | `NCT05984277` | `evidence_review.source_references` + NSCLC program evidence (eVolve-Lung02) |
| 14 | bintrafusp alfa | `NCT03631706` | `evidence_review.source_references` (INTR@PID Lung 037) |
| 17 | HCC cadonilimab | `NCT04444167` | `evidence_review.source_references` |
| 19 | HCC rilvegostomig | `NCT05775159` | `evidence_review.source_references` |

Record 03 has `NCT05899608` in the NSCLC program table, but that is HARMONi-3 only while the label row merges multiple trials, so it is **not** a safe single mapping. Records 02, 04, 12, 18, 22, and 24 have no explicit NCT in their own evidence fields; no identifier was inferred. Records 05, 06, 08, 09, 10, 11, 13, 15, 16, 20, 21, 23, 25, 26, 27, and 28 already carry a study ID.

The remaining 7 missing study IDs (02, 04, 12, 18, 22, 24, plus the ambiguous 03) require source verification or are rejected/out-of-scope; they are not computationally inferable.

---

## 7. Feature-Store Blockers and What Can Be Corrected

| Indication | Numerical completeness | Readiness blocker | Correctable without changing biology? |
|---|---|---|---|
| NSCLC | 8/8 rows complete, exact 11-feature order | `training_ready=false`; biological status **NOT BIOLOGICALLY VALIDATED**; `clinical_labels_attached=false` | **No.** The blocker is a scientific decision/human review, not a formatting defect. No value is missing. |
| HCC | 9/9 rows complete, exact 11-feature order | `feature_readiness=review_required` (patient coverage varies by pair); `training_readiness=blocked` (two target-pair groups tied at equal phase ranks) | **Metadata only:** the per-pair patient coverage and explicit exclusions are already recorded. The tied phase ranks are a **label** problem, not a feature problem. Clearing `review_required` needs human review. No imputation is permitted. |
| HNSCC | 9/9 rows **incomplete**; `safety_score` missing in every row | `normal_split: unavailable`; no patient IDs; PBL/CD45 provenance unresolved | **No.** A missing biological safety feature cannot be imputed. A normal head-and-neck reference or an approved alternative safety definition is required. |
| PDAC | No store | No `data/precomputed_features_pdac.json`; only a 2,000-HVG checkpoint | **No.** Requires new feature generation with full-gene target coverage and a normal reference; biological validation is out of scope. |

What *can* be corrected computationally without changing biological meaning:

- Record the already-verified per-pair patient coverage and exclusions explicitly in a versioned feature-store provenance update (HCC), without altering any feature value.
- Normalize metadata fields and attach the five source-grounded study IDs in a superseding label-proposal version.
- Re-run the canonical feature-contract validator to confirm `FEATURE_ORDER` and finiteness (already true for NSCLC/HCC).
- Regenerate readiness evidence and leakage-safe split proofs (engineering only).

What **cannot** be corrected without review or new data:

- Changing `training_ready` from `false` to `true` (requires biological validation/human review).
- Filling `safety_score` for HNSCC (requires normal reference or approved alternative; no imputation).
- Resolving HCC phase-rank ties (requires scientific label policy).
- Creating a PDAC feature store (requires new computation and scope decision).
- Upgrading NSCLC/HCC/HNSCC biological classifications.

---

## 8. Is There an Independent, Outcome-Labeled Cohort for External Evaluation?

**No.** The repository contains only the four discovery cohorts (GSE131907, GSE156625, GSE164690, GSE205013) and their derived features. None is an independent outcome-labeled evaluation cohort, and no external holdout is staged under `data/`. `docs/task_10d_104_pairwise_training_readiness_checklist.md` (G8) and the Task 10D.116 audit both record **0 external outcome-labeled cohorts**.

Consequences:

- G8 is blocked for every indication.
- A model fitted on the current programs could not be evaluated on untouched external data.
- Internal connected-component holdout is leakage-safe but is **not** an independent external evaluation and cannot substitute for G8 under the current contract.

---

## 9. Reconciliation with Executable G1–G10 Gates (Task 10D.116)

| Gate | Status | Reconciliation with this audit |
|---|---|---|
| **G1** Prediction unit & claim | **BLOCKED** | Labels are program/trial records; features are target-pair summaries. 11 NSCLC programs attach to 8 pairs, and 6 `(indication, pair)` groups contain duplicate programs. No owner-approved unit or regimen-attribution rule exists. |
| **G2** Approved endpoint | **BLOCKED** | `NONE_APPROVED`; `NO_DEFENSIBLE_PAIRWISE_ENDPOINT`. This audit found no evidence that changes that decision. |
| **G3** Positive/negative/tie curation | **BLOCKED** | 0 accepted, 0 positive, 0 negative, 0 non-null values, 0 ties, 0 inconclusive resolved. Rejected records are exclusions, not negatives. |
| **G4** Provenance & review | **BLOCKED** | 0/28 provenance-valid; 0/28 review-approved; `evidence_type` missing on 28/28; `evidence_identifier` missing on 12/28; valid ISO date on only 2/28. |
| **G5** Validated comparisons | **BLOCKED** | `pairwise_comparisons.csv` has 0 rows; no non-tied accepted comparison exists. |
| **G6** Validated feature stores | **BLOCKED** | NSCLC not biologically validated; HCC `review_required`/`blocked`; HNSCC 0/9 complete (missing `safety_score`); PDAC store absent. |
| **G7** Independence & connected components | **BLOCKED** | `patient_group_id` null 28/28; `study_group_id` null 12/28; 6 duplicate `(indication, pair)` groups; shared evidence sources; no accepted rows to form components. |
| **G8** Leakage-safe splits & external holdout | **BLOCKED** | No independent external outcome-labeled cohort; 0 training rows. |
| **G9** Pipeline contract & reproducibility | **ENGINEERING PASS** | Canonical 11-feature order, fail-closed validators, connected-component splitter, guarded trainer, and tests pass (Task 10D.116). This is necessary but **not sufficient**; it does not create labels, endpoint approval, or external evidence. |
| **G10** Scientific-owner authorization | **BLOCKED** | No written authorization; serving remains fail-closed (`503`). |

---

## 10. Computationally Resolvable vs Review/New-Evidence Blockers

### A. Computationally resolvable (metadata/engineering only; no biological change)

1. Add the five source-grounded study IDs to a **superseding** label-proposal version (01, 07, 14, 17, 19).
2. Normalize the two already-exact dates (07, 14) and derive full ISO dates for records whose primary source contains an exact date.
3. Populate `evidence_type` and `evidence_identifier` from already-cited primary sources where the source explicitly supplies them (requires source verification, but no new biology).
4. Record HCC per-pair patient coverage/exclusions in versioned provenance (values already present; no feature change).
5. Re-run feature-contract, readiness, and leakage-safety evidence (already passing engineering checks).
6. Split composite records 03 and 04 into separate source records (metadata restructuring, not label creation).

These actions reduce G4/G7 metadata gaps but **cannot** make any record eligible.

### B. Requiring qualified scientific review or governance approval

1. G1 prediction unit and combination-attribution rule.
2. G2 endpoint definition and approval (with `approval_reference`).
3. G3/G4 label value extraction, provenance verification, conflict adjudication, and `APPROVED` review references.
4. G6 biological-validation decisions for NSCLC/HCC/HNSCC and resolution of HCC phase-rank ties.
5. G7 independence sign-off on the final group structure.
6. G10 written training authorization.

### C. Requiring new external evidence or new data

1. G8 independent, outcome-labeled external cohort.
2. HNSCC normal head-and-neck reference (or approved alternative safety definition) to compute `safety_score` without imputation.
3. PDAC feature store and full-gene target coverage (only if scope is explicitly expanded).
4. Primary-source outcomes for Tier B records that currently have only registry/maturity evidence.
5. A verified negative outcome under the same endpoint (critical for G3; none exists today).

---

## 11. Earliest Defensible Training-Readiness Decision

**Current decision: NO-GO. Training is not authorized now.**

The earliest defensible path is not a software milestone; it is a scoped scientific package:

1. **G1:** scientific owner selects one prediction unit (program-level or pair-level) and one indication.
2. **G2:** scientific owner approves one `EndpointDefinition` with population, line, comparator, timepoint, attribution rule, and approval reference.
3. **G3/G4:** qualified reviewers extract at least one **positive** and one **negative** accepted label under that endpoint, with verified provenance and signed review references. This must include a genuine negative/failed outcome, not a rejected record.
4. **G7/G5:** build the verified group structure and validated non-tied comparisons; require at least 4 independent connected components and non-degenerate classes.
5. **G6:** move the selected feature store to `training_ready=true` through biological validation/human review (no imputation).
6. **G8:** stage an independent outcome-labeled external cohort before fitting.
7. **G10:** obtain written authorization only after G1–G9 pass.

Until steps 1–4 exist, the earliest possible **readiness re-review** cannot occur. Even then, **training must remain blocked until G6, G8, and G10 also pass**. There is no indication for which all of these are currently close: NSCLC has the most labels but is not biologically validated; HCC is partially supported but has only two eligible pair groups tied at the same phase rank; HNSCC lacks `safety_score`; PDAC is out of biological scope.

The first realistic re-decision point is therefore: **after a scoped G1–G4 package for one indication is completed and independently reviewed** — not after any additional engineering test.

---

## 12. Constraints Honored and Verification

- No synthetic biological label was created.
- No cluster ID, `stage_rank`, or descriptive cluster annotation was used as a target.
- No pending or rejected record was promoted to accepted.
- No endpoint, patient identifier, study identifier, provenance, approval, or external result was invented.
- PDAC remains computationally validated only; biological validation remains out of scope.
- Existing dataset classifications and source data were preserved.
- No model training was started.
- No commit, push, reset, or discard occurred.
- The curated proposal JSON and all feature stores are unchanged; the matrix is a new read-only artifact generated by `scripts/task_10d_119/build_label_eligibility_matrix.py`.

**Final counts:** eligible **0**; not eligible **28** (pending review **20**, rejected **8**, uncertain **0**). **Approved endpoint: none.**
