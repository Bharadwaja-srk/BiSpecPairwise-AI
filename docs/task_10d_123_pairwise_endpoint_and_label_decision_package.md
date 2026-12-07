# Task 10D.123 — Pairwise Endpoint and Label Decision Package

**Prepared for:** Qualified Scientific Owner  
**Date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Overall Governance & Training Status:** **`NO-GO / BLOCKED`** (`scientific_endpoint_registry = NONE_APPROVED`; **`0 / 30`** accepted v2 labels; **`0`** validated pairwise comparisons; **`models/` empty**; serving fail-closed at `HTTP 503`)  
**Decision-Package Scope:** Governance decision brief only. **No endpoint is approved, no label value is assigned, no pending/rejected record is promoted, and no training is authorized by this document.**

**Verified Companion Artifacts:**
- **Remediated Candidate Proposal (`30` records):** [curated_label_proposal_v2.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/target_universe/curated_label_proposal_v2.json) (`SHA-256: 56ff1ba480639f04daf92b6b6506136068e475c10638fceafb30a50922fa8b82`; supersedes `28`-record [curated_label_proposal_v1.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/target_universe/curated_label_proposal_v1.json))
- **Task 10D.119 Audits & Remediation:** [task_10d_119_pairwise_endpoint_label_eligibility.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_pairwise_endpoint_label_eligibility.md), [task_10d_119_training_blocker_resolution_plan.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_training_blocker_resolution_plan.md), [task_10d_119_metadata_remediation.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_metadata_remediation.md)
- **Read-Only Package Verification:** [build_decision_package_artifacts.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/scripts/task_10d_123/build_decision_package_artifacts.py) -> [task_10d_123_decision_summary.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_123_decision_summary.json) & [task_10d_123_record_disposition_matrix.csv](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_123_record_disposition_matrix.csv)

---

## 1. Candidate Prediction Units and Their Limitations

Source context: [task_10d_18_nsclc_estimand_endpoint_decision.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_18_nsclc_estimand_endpoint_decision.md), [task_10d_104_pairwise_pipeline_architecture.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_104_pairwise_pipeline_architecture.md), and [task_10d_123_decision_summary.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_123_decision_summary.json).

| Candidate Prediction Unit | Data Representation Today | Structural & Scientific Limitations |
|---|---|---|
| **Option U1: `(target_pair, indication)`** | Used by all feature stores (`8` NSCLC pairs, `9` HCC pairs, `9` incomplete HNSCC pairs; `11` canonical scRNA-seq/pathway/embedding features). | **Program-collapsing & pseudo-replication:** Multiple distinct molecules, constructs, regimens, and outcomes map to the same canonical target pair (`8` repeated `(indication, target_pair)` groups across v2; e.g., NSCLC `CTLA4__PDCD1` spans Phase III futility `volrustomig` and Phase Ib/II ORR `cadonilimab+anlotinib`; HNSCC `CTLA4__PDCD1` spans consolidation Ph3 and R/M Ph2; NSCLC `CD274__TNFRSF9` mixes Ph3 `acasunlimab` and PR-only rejected `opamtistomig`). Cannot isolate bispecific contribution without losing drug/trial identity. |
| **Option U2: `(program_id / study_group_id, indication)`** | Native unit of `curated_label_proposal_v2.json` (`30` trial/program records) and `clinical_program_evidence.csv`. | **Feature blindness & cross-axis correlation:** BSPAI's `11` features depend solely on `(target_pair, indication)` and are identical for different drugs/regimens sharing a target pair unless validated program-context features (modality, partner drug, biomarker restriction, line) are added. `audit_independence` flags `8` repeated pair groups, `8` shared program families (`KN046` x4, `cadonilimab`/`rilvegostomig`/`volrustomig` x3, `ivonescimab`/`opamtistomig`/`petosemtamab`/`zenocutuzumab` x2), and `2` shared sources (`NCT02912949`, `mykxlg.com`), requiring connected-component grouping across all axes. |
| **Option U3: `(patient, indication)`** | Exists **only** inside scRNA-seq cohorts (`12` NSCLC v2 people, `14` HCC tumor patients, `18` HNSCC cases). | **Unsuitable as clinical outcome unit:** `patient_group_id` is `null` on **`30 / 30`** clinical label candidates because clinical trials enroll separate populations with zero verified subject-level linkage to GEO scRNA-seq donors. Retained strictly for expression/safety provenance checks. |

---

## 2. Candidate Endpoints and Why None Is Currently Approved

Both [curated_label_proposal_v2.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/target_universe/curated_label_proposal_v2.json) (`scientific_endpoint_registry = "NONE_APPROVED"`) and [endpoint_assessment.json](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/data/training/nsclc_v2_3/endpoint_assessment.json) (`decision = "NO_DEFENSIBLE_PAIRWISE_ENDPOINT"`) confirm **zero approved endpoints** and **`0` validated rows** in `data/training/nsclc_v2_3/pairwise_comparisons.csv`.

| Candidate Endpoint | Why Not Currently Approved |
|---|---|
| **1. Legacy `stage_rank` (`0`–`4`, `ml/data/clinical_stages.py`)** | **Invalid hybrid surrogate:** Conflates development phase (`Approved = 0`, `Ph3 = 1`, `Ph1/2 = 2`) with trial discontinuation (`volrustomig` Ph3 futility and `bintrafusp alfa` Ph3 futility coded `rank 4`, placing stopped Phase III below early Phase I/II), mixes monotherapy with combinations, and produces unresolved same-pair conflicts/ties. Strictly excluded from training. |
| **2. Program Development Maturity (Highest Phase Attained at Cutoff)** | **Descriptive operational maturity, not efficacy:** Reflects trial timing and sponsor prioritization; `10` v2 pending records have registry maturity without efficacy readouts, and `rilvegostomig` (`ARTEMIDE-Lung02`/`03`) or `petosemtamab` (`LiGeR-HN1`/`HN2`) tie at identical phase without discriminating pair merit. |
| **3. Trial Disposition (Active/Approved vs Futility/Portfolio Stop)** | **Non-ordinal & etiologically mixed:** Futility stops (`NCT05984277`, `NCT03631706`) or portfolio reprioritizations (`acasunlimab NCT05117242`) are not equivalent to verified primary-endpoint effect ordering unless paired with a prespecified comparator and statistical failure result. |
| **4. Harmonized Clinical Efficacy (`ORR`, `DOR`, `PFS`, `OS`, or Full Approval)** | **Unharmonized across six required protocol axes:** Records vary across comparator (`single-arm` vs `pembrolizumab`/`chemotherapy`), metric (`ORR/DOR` vs `PFS/OS`), setting (`EGFR exon20ins`, `NRG1+`, `1L PD-L1+`, `post-cCRT`, `R/M`), treatment line, combination attribution (`+anlotinib`, `+lenvatinib`, `+chemo`, `+pembro`), and result verification. Single-arm biomarker ORR cannot be ranked directly against randomized PFS/OS or missing interim trials. |
| **5. Binary Endpoint Success (`1` vs `0`)** | **Zero approved rule and zero verified negatives:** No common prespecified success rule exists across indications, `0 / 30` records carry `label_value`, and **zero (`0`) protocol-verified negative efficacy failures** exist today to form binary contrasts without coercing exclusions/missing data to `0`. |

---

## 3. Label Definitions Requiring Scientific Owner Approval

Under [ml/labels/schema.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/ml/labels/schema.py), [ml/labels/provenance.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/ml/labels/provenance.py), [ml/labels/comparisons.py](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/ml/labels/comparisons.py), and [task_10d_104_pairwise_data_contract.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_104_pairwise_data_contract.md), no label can carry `label_status = ACCEPTED` until the scientific owner registers a versioned `EndpointDefinition` (`scientifically_approved = True`, `approval_reference`) and approves formal operational definitions for all four outcomes:

1. **Positive (`label_status = ACCEPTED`, superior numeric `label_value`):** Primary regulatory/peer-reviewed source (`CLINICAL_EVIDENCE` only) establishes superiority or prespecified response threshold under the exact `EndpointDefinition` (matching population, line, comparator, follow-up cutoff, and combination-attribution rule), passing `validate_label_provenance` (`VERIFIED`, full ISO `YYYY-MM-DD`, zero conflicts) plus `scientific_review_status = APPROVED`.
2. **Negative (`label_status = ACCEPTED`, inferior numeric `label_value`):** Strictly a **protocol-verified primary-endpoint failure or quantitatively lower outcome under the identical `EndpointDefinition`** (documented population, comparator, and analysis cutoff). **Never** inferred from curation `REJECTED`, ongoing trials, missing results, or portfolio termination. *(Currently `0` exist.)*
3. **Tie (`ComparisonDirection.EQUAL`, comparison `label_status = UNCERTAIN`):** Preserved explicitly whenever $v_A = v_B$ (or within a scientific-owner prespecified equivalence margin); **excluded from ordered binary labels `(0/1)`** rather than broken arbitrarily.
4. **Inconclusive / Unresolved (`UNCERTAIN` or `PENDING_REVIEW`, `label_value = null`) & Curation Exclusions (`REJECTED`):** Unpublished/ongoing trials (`Tier B`), interim/unseparated combinations or conflicting sources, out-of-scope cohorts (`Tier D`), and scope/source exclusions (`Tier R`) must remain non-trainable and distinct from negative clinical outcomes.

---

## 4. Evidence and Provenance Gaps Across All `30` v2 Candidates and Feature Stores

### 4.1 Proposal-Wide Gaps (`curated_label_proposal_v2.json` — `30 / 30` Fail Pairwise Eligibility)

Following Task `10D.119` metadata-only cleanup (`v1` parents `#03` and `#04` split into `4` single-trial child records):
- **Status counts:** `0` `ACCEPTED`, **`22` `PENDING_REVIEW`** (`12` NSCLC, `4` HCC, `4` HNSCC, `2` PDAC), **`8` `REJECTED`** (`5` NSCLC, `2` HCC, `1` PDAC, `0` HNSCC), `0` `UNCERTAIN`.
- **Universal blockers (`30 / 30` records):** `label_value = null` (`30/30`), `endpoint_name = null` (`30/30`), `endpoint_definition = null` (`30/30`), `provenance_status = UNVERIFIED` (`30/30`), `scientific_review_status = PENDING_REVIEW` (`30/30`), `patient_group_id = null` (`30/30`).
- **Residual metadata gaps after v2 remediation:** Missing exact ISO `evidence_date` on **`28 / 30`** (only v2 `#09` `2026-08-17` and `#16` `2021-01-20` verified), missing `study_group_id` on **`6 / 30`** (`02`, `03`, `14`, `20`, `24`, `26`), missing `evidence_identifier` on **`2 / 30`** (`14`, `20` single-PR `opamtistomig`), and **`12 / 30`** lacking complete feature-store attachment (`18/30` match finite store pairs in `NSCLC`/`HCC`, **`0/4`** in `HNSCC`, **`0/3`** in `PDAC`).
- **Governance tooling sync note:** `ml/training/readiness.py:evaluate_repository_readiness()` still inspects `curated_label_proposal_v1.json` (`28` records) rather than `curated_label_proposal_v2.json` (`30` records); both report `0` accepted labels and `verdict = BLOCKED`.

### 4.2 Feature-Store & Biological Blockers (Gate `G6`)

| Indication | Complete Store Pairs | Preserved Biological Status & Blocking Gaps |
|---|---|---|
| **NSCLC (`GSE131907`)** | `8 / 8` (`13/17` v2 rows match pair) | **`NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT`** (`HUMAN SCIENTIFIC REVIEW PENDING`; [task_10d_84](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_84_nsclc_final_biological_validation_decision.md)); `tLung` TME proxy; `training_ready = false`; `0` clinical labels. |
| **HCC (`GSE156625`)** | `9 / 9` (`5/6` v2 rows match pair) | **`PARTIALLY BIOLOGICALLY SUPPORTED`** (`HUMAN REVIEW PENDING`); `feature_readiness = review_required` (pair patient coverage varies; explicitly logged in `patient_coverage_provenance_v1_1.json`); `training_readiness = blocked` (phase ties). |
| **HNSCC (`GSE164690`)** | **`0 / 9`** (`0/4` v2 rows usable) | **`PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only`** (`HUMAN SCIENTIFIC REVIEW PENDING`); **`9/9` incomplete (`safety_score = NaN`, zero normal tissue)**; integer count scale & `8/9` rows `PBL`-contaminated ([task_10d_121](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_121_hnscc_safety_score_normal_reference_assessment.md)); `LGR5` omitted from `target_universe_draft_v2` (`63` vs `64`). |
| **PDAC (`GSE205013`)** | **`0`** (store absent) | **Biological validation out of scope** (Task `10D.66` computationally validated `pdac_200k.h5ad` HVG checkpoint only; no feature store, no normal pancreas reference). |

### 4.3 Candidate-by-Candidate Disposition & Gap Table (All `30` v2 Records)

All `30` records also appear with full provenance diagnostics in [task_10d_123_record_disposition_matrix.csv](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_123_record_disposition_matrix.csv). Every row lacks `endpoint_name`, `endpoint_definition`, `label_value`, `patient_group_id`, `VERIFIED` provenance, and `APPROVED` review.

| # | Ind | Pair | Program | v2 ID (`evidence_identifier`) | Outcome Signal & Primary Content Gap | Additional Gaps (`date` / `sg` / feature / scope) | Tier & Required Disposition |
|---:|---|---|---|---|---|---|---|
| `01` | NSCLC | `EGFR__MET` | `amivantamab` | `NCT02609776` | Direct FDA approval in `EGFR exon20ins`; no common endpoint or transfer rule | Missing ISO `date`; bio-val `NSCLC` blocked | **Tier A — `PENDING_REVIEW`** |
| `02` | NSCLC | `ERBB2__ERBB3` | `zenocutuzumab` | `NCT02912949` | Direct single-arm ORR/DOR in `NRG1+`; shared source with `#24`; no comparator/common endpoint | Missing ISO `date` & `study_group_id` | **Tier A — `PENDING_REVIEW`** |
| `03` | NSCLC | `PDCD1__VEGFA` | `ivonescimab` (HARMONi-2) | `PMID:40057343` | Randomized PFS/OS (`HARMONi-2`); unharmonized with single-arm/ORR trials | Missing ISO `date` & `study_group_id` | **Tier A — `PENDING_REVIEW`** |
| `04` | NSCLC | `PDCD1__VEGFA` | `ivonescimab` (HARMONi-3) | `NCT05899608` | Ongoing Phase III protocol only; **`0` efficacy results** | Missing ISO `date` | **Tier B — `PENDING_REVIEW`** |
| `05` | NSCLC | `CD274__CTLA4` | `KN046` (`NCT03838848`) | `NCT03838848` | Phase II BIRC ORR in platinum-pretreated NSCLC; distinct study from `#06` | Missing ISO `date`; repeated `(NSCLC, CD274__CTLA4)` | **Tier A — `PENDING_REVIEW`** |
| `06` | NSCLC | `CD274__CTLA4` | `KN046` (`NCT04054531`) | `NCT04054531` | Phase II 1L ORR + chemo; Ph3 assertion excluded as unverified | Missing ISO `date`; combo attribution | **Tier A — `PENDING_REVIEW`** |
| `07` | NSCLC | `PDCD1__TIGIT` | `rilvegostomig` (Lung02) | `NCT06692738` | Phase III registry protocol only; **`0` results**; same pair as `#08` | Missing ISO `date`; repeated pair | **Tier B — `PENDING_REVIEW`** |
| `08` | NSCLC | `PDCD1__TIGIT` | `rilvegostomig` (Lung03) | `NCT06627647` | Phase III registry protocol only; **`0` results**; same pair as `#07` | Missing ISO `date`; repeated pair | **Tier B — `PENDING_REVIEW`** |
| `09` | NSCLC | `CTLA4__PDCD1` | `volrustomig` (eVOLVE-Lung02) | `NCT05984277` | Futility disposition (`2026-08-17`); lacks verified primary-endpoint failure comparator | Has ISO `date`; needs verified primary endpoint stats | **Tier B — `PENDING_REVIEW`** |
| `10` | NSCLC | `CD274__TNFRSF9` | `acasunlimab` | `NCT06635824` | Phase III protocol only; **`0` results** (keep separate from terminated `NCT05117242`) | Missing ISO `date`; repeated pair | **Tier B — `PENDING_REVIEW`** |
| `11` | NSCLC | `CD274__TGFB1` | `SHR-1701` | `NCT07619911` | TGF-beta ligand-trap construct; `TGFB1` outside 63-gene universe; `0` Ph2 results | Missing ISO `date`; no feature row | **Tier R — Remain `REJECTED`** |
| `12` | NSCLC | `IL2__PDCD1` | `IBI363` | `NCT07217301` | IL-2 cytokine fusion modality; `IL2` outside 63-gene universe; `0` Ph3 results | Missing ISO `date`; no feature row | **Tier R — Remain `REJECTED`** |
| `13` | NSCLC | `CD3E__CEACAM5` | `cibisatamab` | `NCT02650713` | Early solid-tumor trial; NSCLC-specific outcome unverified; review-only citing | Missing ISO `date`; no feature row | **Tier R — Remain `REJECTED`** |
| `14` | NSCLC | `CD274__TNFRSF9` | `opamtistomig` | `null` | Single company press release milestone only; shared source with `#20`; `0` outcomes | Missing ISO `date`, `evidence_identifier`, `study_group_id` | **Tier R — Remain `REJECTED`** |
| `15` | NSCLC | `LAG3__PDCD1` | `tobemstomig` | `NCT04140500` | Phase I/II partial NSCLC signal; unharmonized subgroup & alias (`sabestomig`) | Missing ISO `date` | **Tier A — `PENDING_REVIEW`** |
| `16` | NSCLC | `CD274__TGFB-PATHWAY` | `bintrafusp alfa` | `NCT03631706` | Phase III futility (`2021-01-20`), but TGF-beta trap construct outside 63-gene scope | Has ISO `date`; no feature row | **Tier R — Remain `REJECTED`** |
| `17` | NSCLC | `CTLA4__PDCD1` | `cadonilimab+anlotinib` | `NCT04646330` | Single-arm Phase Ib/II ORR + anlotinib; combination attribution unseparated | Missing ISO `date`; shares pair with `#09` | **Tier A — `PENDING_REVIEW`** |
| `18` | HCC | `CD274__CTLA4` | `KN046` (+lenvatinib) | `NCT04542837` | 55-patient single-arm Phase II ORR/PFS/OS; partner drug attribution unresolved | Missing ISO `date`; HCC store `review_required` | **Tier A — `PENDING_REVIEW`** |
| `19` | HCC | `CTLA4__PDCD1` | `cadonilimab` (+lenvatinib) | `NCT04444167` | Phase Ib/II ORR/PFS/OS; differs from `#18` endpoint/regimen | Missing ISO `date`; shares pair with `#23` | **Tier A — `PENDING_REVIEW`** |
| `20` | HCC | `CD274__TNFRSF9` | `opamtistomig` | `null` | Single press release only; shared source with `#14`; `0` outcomes | Missing ISO `date`, `evidence_identifier`, `study_group_id` | **Tier R — Remain `REJECTED`** |
| `21` | HCC | `PDCD1__TIGIT` | `rilvegostomig` | `NCT05775159` | Phase II modular appendix/registry only; **`0` HCC results** | Missing ISO `date` | **Tier B — `PENDING_REVIEW`** |
| `22` | HCC | `IL2__PDCD1` | `unnamed-PD1-IL2` | `NCT07644208` | Unnamed drug + cytokine-fusion modality + estimated-start protocol (`0` results) | Missing ISO `date`; no feature row | **Tier R — Remain `REJECTED`** |
| `23` | HCC | `CTLA4__PDCD1` | `cadonilimab` (+regorafenib) | `NCT05773105` | Registry protocol only; phase & publication absent (`0` results) | Missing ISO `date`; shares pair with `#19` | **Tier B — `PENDING_REVIEW`** |
| `24` | PDAC | `ERBB2__ERBB3` | `zenocutuzumab` | `NCT02912949` | Single-arm `NRG1+` PDAC subgroup ORR/DOR; shares `NCT02912949` with `#02` | Out of bio scope; missing `date`, `study_group_id`, feature store | **Tier D — `PENDING_REVIEW`** |
| `25` | PDAC | `CD274__CTLA4` | `KN046` | `NCT05149326` | Phase III protocol (OS primary); **`0` results** | Out of bio scope; missing `date` & feature store | **Tier D — `PENDING_REVIEW`** |
| `26` | PDAC | `CTLA4__PDCD1` | `cadonilimab` | `DOI:10.1016/j.isci.2025.113136` | Retrospective observational (`n=52`); confounded design unsuitable for ranking | Out of bio scope; missing `date`, `study_group_id`, feature store | **Tier R — Remain `REJECTED`** |
| `27` | HNSCC | `CTLA4__PDCD1` | `volrustomig` (post-cCRT) | `NCT06129864` | Phase III consolidation protocol; **`0` results** | Missing `date`; HNSCC `safety_score = NaN` | **Tier B — `PENDING_REVIEW`** |
| `28` | HNSCC | `CTLA4__PDCD1` | `volrustomig` (R/M Ph2) | `NCT06535607` | Phase II interim ORR (`DCO 2025-08-15`); blood PD is not tumor scRNA efficacy | Missing `date`; HNSCC `safety_score = NaN` | **Tier A — `PENDING_REVIEW`** |
| `29` | HNSCC | `EGFR__LGR5` | `petosemtamab` (LiGeR-HN1) | `NCT06525220` | Phase III +pembrolizumab protocol; **`0` results**; `EGFRxLGR5` mechanism not in registry text | Missing `date`; `LGR5` unapproved (`63` universe); `safety_score = NaN` | **Tier B — `PENDING_REVIEW`** |
| `30` | HNSCC | `EGFR__LGR5` | `petosemtamab` (LiGeR-HN2) | `NCT06496178` | Phase III monotherapy vs IC protocol; **`0` results**; same pair as `#29` | Missing `date`; `LGR5` unapproved; `safety_score = NaN` | **Tier B — `PENDING_REVIEW`** |

---

## 5. Exact Decisions the Scientific Owner Must Make

Training cannot proceed until the qualified scientific owner issues explicit written rulings across Decisions **D1–D7** (corresponding to readiness gates `G1`–`G10`):

1. **D1 — Pilot Indication & Target-Universe Scope (`G1`, `G6`):** Select the target indication for any initial scoped pilot (**NSCLC** has `10`/`17` outcome/pending potential once harmonized, **HCC** has `4` pending but only `2` pair groups and phase-rank ties, **HNSCC** is blocked on `safety_score = NaN`, **PDAC** remains out of scope) and decide whether to expand `target_universe_draft_v2` (`63` -> `64`) to admit `LGR5` (`EGFR__LGR5`, [lgr5_eligibility_draft.md](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/target_universe/lgr5_eligibility_draft.md)) or admit excluded fusion modalities (`TGFB1`, `IL2`).
2. **D2 — Canonical Prediction Unit & Program Attribution Policy (`G1`, `G7`):** Formally choose `(program_id / study_group_id, indication)` (requiring validated drug/regimen covariates alongside pair expression) versus `(target_pair, indication)` (requiring an explicit aggregation/deduplication policy across multi-program pairs such as `CTLA4__PDCD1` and `CD274__CTLA4`).
3. **D3 — Objective & Versioned `EndpointDefinition` Registry (`G2`):** Approve **or exclude** descriptive development-maturity modeling, and define/sign at least one formal `EndpointDefinition` (`endpoint_name`, numeric scale, `higher_is_better`/`lower_is_better`, biomarker & line eligibility, comparator standard, follow-up cutoff, censoring rule, and monotherapy vs combination partner attribution rule, with non-empty `approval_reference`).
4. **D4 — Valid Negative-Outcome Qualification Criteria (`G3`):** Specify what primary-source failure evidence qualifies as an `ACCEPTED` negative (`0`) outcome under D3 (e.g., whether a protocol-verified primary PFS/OS failure summary from `NCT05984277` qualifies), while keeping missing/ongoing/rejected rows barred from class `0`.
5. **D5 — Primary-Source Extraction & ISO Date Sign-Off (`G3`, `G4`):** Authorize qualified clinical reviewers to extract numeric `label_value`, full ISO `YYYY-MM-DD` `evidence_date`, missing `study_group_id` values (`#02`, `#03`), `provenance_status = VERIFIED`, conflict adjudication, and `scientific_review_reference` ONLY for records matching the approved D1–D4 policy.
6. **D6 — Feature-Store & Biological Review Sign-Off (`G6`):** Complete human biological validation reviews (`NSCLC` [task_10d_92](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_92_nsclc_human_review_addendum_v1.md), `HCC` / `HNSCC` [task_10d_112](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_112_hcc_hnscc_handoff_readiness_report.md)), resolve HCC patient-coverage provenance, and select HNSCC's `safety_score` path per [task_10d_121](file:///c:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_121_hnscc_safety_score_normal_reference_assessment.md).
7. **D7 — External Evaluation Cohort & Split Threshold (`G7`, `G8`, `G10`):** Designate and freeze an independent, external outcome-labeled evaluation cohort (`0` staged today), confirm `>=4` independent connected components with non-degenerate positive/negative balance before CV, and withhold written `G10` training authorization until all G1–G9 gates pass.

---

## 6. Exact Record Disposition: Pending vs Rejected (`0` Accepted Today)

| Required Governance Status | Count | v2 Record Indices | Rule Until Owner Decision |
|---|---:|---|---|
| **`ACCEPTED`** | **`0`** | *None* | Forbidden until D1–D5 complete (`label_value` stays `null`). |
| **`PENDING_REVIEW` — Tier A (Outcome-Bearing Review Queue)** | **`10`** | `01, 02, 03, 05, 06, 15, 17, 18, 19, 28` | Hold `PENDING_REVIEW` (`label_value = null`). Re-review **only after** D1–D4 establish the unit, endpoint, comparator, and combination attribution rules; verify primary sources & ISO dates before assigning values. |
| **`PENDING_REVIEW` — Tier B (Registry / Disposition Only)** | **`10`** | `04, 07, 08, 09, 10, 21, 23, 27, 29, 30` | Hold non-trainable `PENDING_REVIEW`. Keep excluded from efficacy comparisons unless primary efficacy results are reported (or, for `#09` `volrustomig` `NCT05984277`, if primary-endpoint failure meets D4). |
| **`PENDING_REVIEW` — Tier D (PDAC Out of Biological Scope)** | **`2`** | `24, 25` | Hold `PENDING_REVIEW` outside training scope unless PDAC scope changes (`G6` feature store built). |
| **`REJECTED` — Tier R (Construct, Source, or Design Exclusion)** | **`8`** | `11, 12, 13, 14, 16, 20, 22, 26` | Must **remain `REJECTED`**. Never convert to negative (`0`), never impute into training (`ml/labels/adapters.py`). |
