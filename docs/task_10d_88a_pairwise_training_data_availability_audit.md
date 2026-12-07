# Task 10D.88A — Pairwise Training-Data Availability Audit

**Audit date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Audit scope:** Read-only availability and quality audit of existing BSPAI project sources to determine whether genuine, usable data exist to train a baseline pairwise target-combination model. No model was trained, no synthetic labels were created, and no existing files were modified.

---

## 1. Executive summary

**Final Decision:** **INSUFFICIENT DATA FOR SUPERVISED PAIRWISE TRAINING.**

Across all inspected BSPAI datasets, label curation files, feature stores, database schemas, API routes, RAG stores, and model artifacts, there are **0 genuine, validated pairwise target-combination comparison records** and **0 accepted clinical or experimental outcome labels** suitable for supervised pairwise classification or ranking:

- `docs/target_universe/curated_label_proposal_v1.json` holds **28** candidate program records (`NSCLC`: 15, `HCC`: 6, `HNSCC`: 4, `PDAC`: 3), of which **0 are `ACCEPTED`**, **20 are `PENDING_REVIEW`**, and **8 are `REJECTED`**. All **28/28** records have `label_value = null`, `endpoint_name = null`, `endpoint_definition = null`, `evidence_type = null`, `evidence_quality = null`, `patient_group_id = null`, `scientific_review_reference = null`, and `provenance_status = UNVERIFIED` (**0/28** provenance-valid, **0/28** pairwise-eligible).
- `data/training/nsclc_v2_3/pairwise_comparisons.csv` contains **0 data rows** (25 header columns only). Its companion files `dataset_schema.json` and `endpoint_assessment.json` explicitly record `row_count: 0`, `empty_reason: "NO_DEFENSIBLE_PAIRWISE_ENDPOINT"`, `valid_unequal_label_comparisons: 0`, `independent_comparison_groups: 0`, `grouped_folds_feasible: false`, and `training_ready: false`.
- `docs/target_universe/clinical_four_indication_draft_v3.csv` contains **28** curated program/indication records (**18** marked `eligible_training=yes` spanning **9** unique canonical pairs; **10** marked `no`). Its legacy `stage_rank` column (`0`, `1`, `2`, `4`, `NA`) encodes program development maturity (approval/phase) mixed with program disposition (e.g., `stage_rank=4` for futility discontinuation), **not** a harmonized experimental or clinical efficacy outcome, and provides **0** pairwise comparison records.
- Feature stores (`nsclc_feature_store_v2.json`, `hcc_v2/feature_store.json`, and legacy `precomputed_features_{hcc,hnscc,nsclc}.json`), single-cell matrices (`data/processed/*.h5ad`, `data/raw/*`), and computational clustering partitions (`data/processed/experiments/clustering_v1/*`) supply RNA/pathway/Gene2Vec descriptors or cell-cluster assignments rather than therapeutic ground-truth labels (`clinical_labels_attached=false`, `training_ready=false`).
- `models/` contains only `.gitkeep` (no trained model bundle).
- `docs/pilot_v3_lopo.json` is an unreproduced historical snapshot (commit `bf64b67`, 2026-10-16) built on legacy `stage_rank` and incomplete feature rows (`nan_to_num` coercion and cross-indication feature mixing), explicitly marked `metrics_are_current: false` in `docs/pilot_v3_reconciliation.md`.

Evidence-based retrieval via the RAG subsystem (`POST /api/research`, backed by 9 ingested chunks in `data/rag_store/vector_store.json`) and descriptive RNA profiling (`POST /api/expression-analysis` for NSCLC/HCC within documented limits) operate without supervised training, while supervised pairwise classification and pairwise ranking have **no defensible baseline training path yet**.

---

## 2. Sources inspected

All inspections were read-only; `.env` and any secret/credential files were not inspected.

1. **Git and repository layout:** `git status --short`, root directory files, `README.md`, `models/`, `notebooks/`, `outputs/`.
2. **Label curation and target-universe artifacts (`docs/target_universe/`):**
   - `curated_label_proposal_v1.json`
   - `clinical_four_indication_draft_v3.csv`, `clinical_four_indication_draft_v2.csv`, `clinical_four_indication_draft.csv`, `clinical_pairs_draft.csv`
   - `verified_pairs_inventory.csv`, `pairs_v3_eligible.csv`
   - `target_universe_draft_v3.csv`, `target_universe_draft_v2.csv`, `target_universe_draft.csv`
   - `clinical_quality_report.md`, `coverage_report.md`
3. **Training data packages (`data/training/`):**
   - `data/training/nsclc_v2_3/` (`clinical_program_evidence.csv`, `pairwise_comparisons.csv`, `dataset_schema.json`, `endpoint_assessment.json`, `feature_program_mapping.csv`, `program_exclusions.csv`)
   - `data/training/nsclc_v2/`, `nsclc_v2_1/`, `nsclc_v2_2/` (`pairwise_comparisons.csv`)
4. **Feature stores and pathway/embedding resources (`data/`):**
   - `data/features/nsclc_v2/nsclc_feature_store_v2.json`
   - `data/processed/hcc_v2/feature_store.json`, `missingness.csv`, `patient_exclusions.csv`
   - `data/precomputed_features_nsclc.json`, `data/precomputed_features_hcc.json`, `data/precomputed_features_hnscc.json`
   - `docs/feature_availability_matrix.csv`, `data/pathways/kegg_hsa_universe.gmt`, `data/pathways/kegg_manifest.json`, `data/embeddings/gene2vec_dim_200_iter_9.txt`
5. **Single-cell matrices, clustering artifacts, and validation reports:**
   - `data/raw/` directory listing (`GSE131907`, `GSE156625`, `GSE164690`, `GSE205013`, `pdac_200k.h5ad`)
   - `data/pdac_200k_report.json`
   - `data/processed/experiments/clustering_v1/*.json`
   - `docs/task_10d_20_nsclc_pairwise_training_dataset_report.md`, `docs/task_10d_37b_real_label_curation_report.md`, `docs/task_10d_37b_label_provenance_register.md`, `docs/task_10d_38_pairwise_training_feasibility_report.md`, `docs/task_10d_38_training_data_gap_register.md`, `docs/task_10d_67_four_dataset_scientific_validation_report.md`, `docs/task_10d_76_hcc_final_biological_validation_decision.md`, `docs/task_10d_84_nsclc_final_biological_validation_decision.md`, `docs/task_10d_87_hnscc_initial_biological_validation_report.md` (read-only boundary check)
   - `docs/pilot_readiness.md`, `docs/pilot_v3_reconciliation.md`, `docs/pilot_v3_lopo.json`
6. **Backend database schemas, seed scripts, API routes, and ML/RAG pipelines:**
   - `backend/app/database/migrations/001_init.sql`, `002_research_reports.sql`, `003_research_reports.sql`
   - `backend/app/models/database.py`, `backend/app/database/seed_dev.py`
   - `backend/app/api/routes/{analysis,datasets,expression_analysis,features,ranking,targets}.py`, `backend/app/services/target_store.py`
   - `ml/labels/{schema,provenance,comparisons,adapters}.py`, `ml/data/{clinical_stages,pairwise}.py`, `ml/training/train_pairwise.py`, `ml/evaluation/pilot.py`, `ml/service/app.py`
   - `data/rag_store/vector_store.json`, `docs/rag_corpus_manifest.json`, `docs/rag_retrieval_evalset.json`, `docs/rag_retrieval_review.md`
   - `paper.txt` (Zhang et al. 2024 background publication text)

---

## 3. Data inventory

The table below inventories all potentially relevant sources across the project and assesses each against BSPAI pairwise training-data criteria.

| Source / Table | Location | Records | Key Available Fields | Missingness (Critical Fields) | Explicit Target Pairs | Outcome Labels Exist? | Label Provenance | Duplicates | Leakage Risk | Independently Sourced? | Suitable for Supervised Training? |
|---|---|---:|---|---|---|---|---|---|---|---|---|
| **Curated label proposal v1** | `docs/target_universe/curated_label_proposal_v1.json` | 28 | `label_id`, `target_pair`, `indication`, `dataset_id`, `label_status`, `evidence_source`, `evidence_identifier`, `evidence_date`, `study_group_id`, `source_metadata`, `evidence_review` | `label_value` 28/28 null; `endpoint_name` 28/28 null; `endpoint_definition` 28/28 null; `evidence_type` 28/28 null; `evidence_quality` 28/28 null; `patient_group_id` 28/28 null; `scientific_review_reference` 28/28 null; `evidence_identifier` 12/28 null; `evidence_date` 26/28 non-ISO/null | Yes (`target_pair` canonicalized) | **No** (0/28 non-null; 0 accepted) | `provenance_status=UNVERIFIED` (28/28); `scientific_review_status=PENDING_REVIEW` (28/28) | 6 `(indication, target_pair)` groups repeat; 3 shared `evidence_source` URLs | High if split naively (missing `patient_group_id`, incomplete `study_group_id`, shared sources) | Clinical/regulatory URLs are independent of scRNA, but unverified for endpoint use | **No** (`accepted=0`, `provenance_valid=0`, `pairwise_eligible=0`) |
| **NSCLC v2.3 pairwise comparisons** | `data/training/nsclc_v2_3/pairwise_comparisons.csv` (+ `v2`, `v2_1`, `v2_2`) | **0** | 25 typed schema columns (`comparison_id`, `endpoint_id`, `target_pair_1/2`, `program_id_1/2`, `label`, `comparison_direction`, 11 `feature_delta_*`) | 100% empty (0 rows) | Schema only | **No** (0 rows; `NO_DEFENSIBLE_PAIRWISE_ENDPOINT`) | N/A | N/A | N/A | N/A | **No** (empty artifact; `training_ready=false`) |
| **NSCLC v2.3 program evidence** | `data/training/nsclc_v2_3/clinical_program_evidence.csv` | 15 | `program_id`, `drug`, `target1`, `target2`, `canonical_target_pair`, `indication`, `stage_rank` (legacy), `phase_attained_extracted`, `program_disposition_source_text`, `clinical_trial_ids`, `source_evidence_url`, `source_confidence_assessment` | `ordinal_endpoint_label` 15/15 empty; `binary_endpoint_label` 15/15 empty; `clinical_trial_ids` 4/15 empty | Yes (program-level pairs, 12 distinct pairs) | **No** (`efficacy_evidence_status=not_harmonized_from_source_table` 15/15; `endpoint_review=not_comparable_for_pairwise_labeling` 15/15) | Mixed (`verified-fda`, `peer-reviewed+registry`, `registry`, `registry+sponsor-PR`, `review-only`, `company-PR-only`) | Repeated pairs across programs (`PDCD1__TIGIT` ×2, `CTLA4__PDCD1` ×2, `CD274__TNFRSF9` ×2) | Program-to-pair pseudo-replication if collapsed without endpoint rule | Clinical/regulatory records are external to scRNA | **No** (unharmonized endpoints; no comparison labels) |
| **Clinical 4-indication draft v3** (+ v1/v2/draft) | `docs/target_universe/clinical_four_indication_draft_v3.csv` | 28 (18 `eligible_training=yes`) | `drug`, `target1`, `target2`, `indication`, `indication_scope`, `drug_overall_stage`, `indication_stage`, `stage_rank`, `status`, `evidence_date`, `source_url`, `verification_status`, `eligible_training`, `inclusion_rationale` | `stage_rank=NA` for 2 rows; `evidence_date` missing on 1 row and partial YYYY-MM on 25 rows; no efficacy outcome column | Yes (9 unique pairs among 18 `eligible_training=yes`) | **No** (`stage_rank` conflates development phase with futility disposition; not a validated efficacy outcome) | Curated URLs with heterogeneous `verification_status` (includes `company-PR-only`, `review-only`, `pipeline-listing-only`) | Same pair repeated across programs/histologies/indications | Cross-indication shared URLs (`zenocutuzumab`, `opamtistomig`, `Frontiers` review) and same-pair multi-trial rows | External citations exist, but no harmonized outcome adjudication | **No** (raw curation input superseded by `ml/labels/adapters.py` -> `label_value=None`) |
| **Verified pairs inventory / eligible pairs list** | `docs/target_universe/verified_pairs_inventory.csv`, `pairs_v3_eligible.csv` | 13 / 9 | `verified_pairs_inventory.csv`: `target1`, `target2`, `stage_raw`, `stage_rank`, `evidence`, `evidence_url`, `evidence_level`; `pairs_v3_eligible.csv`: `target1`, `target2` | No indication column in either file; no outcomes, no negatives, no comparisons | Yes (target-pair list only) | **No** (8/13 approved pairs share `CD3E`; includes non-oncology, TCR-format, self-pair, unverified) | Secondary review + FDA/news URLs | `pairs_v3_eligible.csv` is a 9-row pair list only | Arm confounding (`CD3E` dominance in 13-row list) | Mixed | **No** (candidate/historical inventory only) |
| **Target universe draft v3** (+ v1/v2) | `docs/target_universe/target_universe_draft_v3.csv` | 64 | `gene_symbol`, `hgnc_id`, `entrez_id`, `uniprot_swissprot`, `go_cc_terms`, `membrane_go_class`, `clinical_status`, `*_coverage`, `inclusion_status` | `clinical_status=none-claimed` for 38/64 genes; no pairs or outcomes | **No** (single genes only) | **No** | HGNC / MyGene / manual curation | 64 unique genes | N/A | Identifier metadata only | **No** (single-gene candidate pool, explicitly `scientifically_approved=false`) |
| **Historical pilot LOPO snapshot** | `docs/pilot_v3_lopo.json` | 18 eligible / 12 attached / 20 comparisons | `eligible_rows`, `representative_rows`, `attached_rows`, `valid_comparisons`, `lopo` (`folds`, `summary`, `design`), `verdict` | Superseded historical snapshot (`metrics_are_current: false` in `pilot_v3_reconciliation.md`) | Yes (pair-diff over legacy `stage_rank`) | **No valid efficacy labels** (derived from legacy `stage_rank` and `nan_to_num` on incomplete HNSCC `safety_score`) | Historical commit `bf64b67` (2026-10-16) | 18 eligible -> 14 representative -> 12 attached | Mixed indication feature spaces during training; imputed missing `safety_score=0.0` | Reused clinical draft + local feature stores | **No** (explicitly disqualified as current evidence) |
| **NSCLC v2 feature store** | `data/features/nsclc_v2/nsclc_feature_store_v2.json` | 8 | 11 canonical features (`target_activity_1/2`, `single_ratio_max/min`, `double_positive`, `safety_score`, `pathway_similarity`, `pathway_shared_count`, `gene_embedding_similarity/distance`, `pearson_correlation`), `patient_features`, `program_records` | 0/8 missing numeric features (`training_ready=false`, `clinical_labels_attached=false`) | Yes (8 candidate pairs) | **No** (`clinical_label_attached=false` on all 8 rows) | `GSE131907` (11 tumor-bearing + 10 matched normal patients), KEGG (`kegg_hsa_universe.gmt`), Gene2Vec | 8 unique pairs | All 8 rows share the same 11-patient NSCLC cohort; `tLung` TME is not validated malignant-only | Expression features only; not outcome-linked | **No** (feature matrix only, no labels) |
| **HCC v2 feature store** | `data/processed/hcc_v2/feature_store.json` | 9 | 11 canonical features, `feature_status`, `readiness_status`, `provenance`, `feature_readiness`, `training_readiness` | 0/9 missing numeric features; 10 patient-pair exclusions in `patient_exclusions.csv` | Yes (9 candidate pairs) | **No** (`clinical_labels_attached=false`; `training_readiness="blocked: two eligible HCC target-pair groups have equal phase ranks"`) | `GSE156625` (14 HCC patients, 58 sections; `louvain` selection under review), KEGG, Gene2Vec | 9 unique pairs | Shared 14-patient cohort; legacy population provenance `review_required` | Expression features only | **No** (feature matrix only, no labels) |
| **Legacy precomputed feature stores** | `data/precomputed_features_{nsclc,hcc,hnscc}.json` | 9 each (27 total; 0 PDAC) | `target1`, `target2`, `tumor`, `features` (11 fields), `missing_features`, `feature_status`, `provenance` | **HNSCC:** 9/9 missing `safety_score` (`NaN`); **NSCLC/HCC:** 0/9 numeric missing, but `HCC` provenance `review_required`; **PDAC:** file absent | Yes (same 9 pairs per store) | **No** | Local `build_feature_store/1.0` over GEO scRNA + KEGG + Gene2Vec | 9 pairs repeated across 3 indications | Shared cohorts; HNSCC count-vs-log scale and PBL/CD45 fraction issues | Local computational features | **No** (features only; no clinical outcomes) |
| **Feature availability matrix** | `docs/feature_availability_matrix.csv` | 16 | `drug`, `target1`, `target2`, `indication`, `tumor_dataset`, 11 feature statuses, `row_completeness` | Historical v2 snapshot (2026-10-11): 16/16 `INCOMPLETE` (2/11 to 8/11) | Yes | **No** (readiness audit table) | Snapshot audit | Mirrors v2 clinical rows | N/A | N/A | **No** (diagnostic table) |
| **scRNA-seq matrices & clustering v1** | `data/raw/*`, `data/processed/*.h5ad`, `data/processed/experiments/clustering_v1/*` | 4 cohorts (73,589–208,505 cells; 21–30 clusters) | Cell × gene expression matrices, sample IDs, Leiden cluster IDs, QC/clustering sidecars | PDAC ends at 200k HVG/PCA test; NSCLC full-gene reconstruction incomplete (stopped at 8k genes); HNSCC/NSCLC biological validation incomplete | **No** | **No** (computational clusters `validated_computational` only) | GEO (`GSE131907`, `GSE156625`, `GSE164690`, `GSE205013`) | Multiple cells/sections/libraries per patient | Cell-level pseudo-replication; mixed tumor/normal/PBL populations | Public GEO scRNA studies | **No** (expression & clustering are not therapeutic ground truth) |
| **Pathway & Gene2Vec resources** | `data/pathways/kegg_hsa_universe.gmt`, `kegg_manifest.json`, `data/embeddings/gene2vec_dim_200_iter_9.txt` | 114 pathways; 24,447 embedding lines | Gene-to-pathway sets (covering 53/64 draft universe genes); 200-d gene vectors | 11/64 universe genes uncovered in KEGG GMT | **No** (single-gene/pathway sets) | **No** | KEGG REST + Gene2Vec `dim_200_iter_9` | N/A | N/A | Public bio resources | **No** (prior feature lookup tables only) |
| **RAG vector store & evalset** | `data/rag_store/vector_store.json`, `docs/rag_corpus_manifest.json`, `docs/rag_retrieval_evalset.json` | 9 chunks (9 sources); 5 eval queries | Text passages, source URLs/IDs, PubMedBERT vectors, 5 retrieval query/source pairs | Small development corpus (9 sources); 3/9 original URLs required Wayback/E-utilities fallback | Mentions in prose only | **No** (retrieval relevance judgments only, no pairwise target-combination outcome labels) | Public papers, CT.gov, FDA/NCI, sponsor PRs | 1 passage per source in `vector_store.json` | Text snippets are unharmonized narrative/protocol mentions | External public documents | **No** (unstructured retrieval corpus only) |
| **PostgreSQL ORM, migrations & dev seed** | `backend/app/models/database.py`, `backend/app/database/migrations/001–003`, `seed_dev.py` | Schema only; seed has 10 dev targets, 3 dev pairs | `targets`, `target_pairs` (`clinical_stage` int, `bsab_name`, `indication`), `analyses`, `predictions`, `reports`, `research_reports`, `evidence` | Application persistence schema; dev seed is explicitly `"DEV-ONLY placeholder; not real biological data"` | `target_pairs` table exists, empty in repo | **No** | Application runtime tables | Unique constraint `(target1_id, target2_id)` | N/A | N/A | **No** (runtime persistence & dev placeholders) |
| **Model artifacts & notebooks** | `models/`, `notebooks/01–06_*.ipynb`, `paper.txt` | 0 models; 6 stub notebooks (~280 B each); 1 reference paper text | `models/.gitkeep`; stub code cells; Zhang et al. 2024 article text | 0 trained models; Table 6 in `paper.txt` is documented in `coverage_report.md` as extraction-ambiguous & excluded | Only prose mentions in `paper.txt` | **No** | Reference publication | N/A | N/A | N/A | **No** |

---

## 4. Pairwise label availability

Strict inspection of the codebase and data artifacts confirms that **zero genuine pairwise labels or pairwise comparisons exist** for supervised training:

1. **Formal comparison records (`data/training/nsclc_v2_3/pairwise_comparisons.csv`):** Contains **0 rows**. `ml/data/nsclc_pairwise_dataset.py` explicitly emits a typed empty table because `data/training/nsclc_v2_3/endpoint_assessment.json` records `decision: "NO_DEFENSIBLE_PAIRWISE_ENDPOINT"` and `pairwise_comparison_count: 0`.
2. **Candidate label records (`docs/target_universe/curated_label_proposal_v1.json`):** Across all **28** candidate records (`NSCLC`: 15, `HCC`: 6, `HNSCC`: 4, `PDAC`: 3):
   - `accepted`: **0**
   - `pending_review`: **20**
   - `uncertain`: **0**
   - `rejected`: **8** (explicitly noted as exclusion for the label objective, *not* negative clinical outcomes)
   - `label_value` non-null: **0 / 28**
   - `training_eligible = true`: **0 / 28**
3. **Diagnostic vs. genuine pairwise comparisons (`docs/task_10d_37b_real_label_curation_report.md`):**
   - Formal persisted comparison records: **0 accepted, 0 rejected, 0 uncertain**.
   - Five in-memory review diagnostics evaluated through `ml/labels/comparisons.py` failed validation (all 5 remained `PENDING_REVIEW` with 6 blocking issues each: missing approved endpoint, missing numeric label values, missing provenance, and missing explicit direction).
4. **Legacy `stage_rank` in `docs/target_universe/clinical_four_indication_draft_v3.csv`:**
   - Contains 28 program/indication rows (18 `eligible_training=yes` across 9 canonical pairs; `stage_rank` counts among eligible rows: rank `0`: 3, rank `1`: 9, rank `2`: 5, rank `4`: 1, rank `3`: 0).
   - `stage_rank` is **not** a valid pairwise efficacy or therapeutic outcome label: it conflates regulatory approval / trial phase (development maturity at a cutoff) with trial termination for futility (`stage_rank=4` for `volrustomig` in NSCLC eVOLVE-Lung02) and omits unharmonized regimen, comparator, biomarker subgroup, and timepoint dimensions.
   - Even under the superseded `ml/evaluation/pilot.py` assembly (reported in `docs/pilot_v3_reconciliation.md`), strict finite-feature filtering reduced the usable set to **10** complete NSCLC attachments (**14** unequal-rank comparisons in NSCLC only, with **2** held-out comparisons in estimable folds), **0** usable comparisons in HCC (all eligible groups tied at rank `2`), **0** complete attachments in HNSCC (missing `safety_score`), and **0** attachments in PDAC (no feature store).
5. **Negative, inconclusive, and independent validation records:**
   - **Negative/inconclusive pairwise comparisons:** **0**. Only two single-program futility discontinuations appear in the curation table (`volrustomig` NSCLC `eVOLVE-Lung02`, marked eligible in legacy v3; `bintrafusp alfa` NSCLC `INTR@PID Lung 037`, marked ineligible trap format), neither of which is a pairwise head-to-head comparison or harmonized efficacy label.
   - **Independent validation information:** **0** external outcome-labeled evaluation cohorts exist anywhere in the repository.

---

## 5. Label quality and provenance

Using the project's own strict validation framework (`ml/labels/schema.py`, `ml/labels/provenance.py`, `ml/labels/comparisons.py`):

- **Schema vs. scientific validity:** All 28 records in `curated_label_proposal_v1.json` pass structural Pydantic serialization (`structural_valid=28`), but **0/28** pass provenance validation (`provenance_valid=0`) and **0/28** pass pairwise eligibility (`pairwise_eligible=0`).
- **Missing provenance fields in `curated_label_proposal_v1.json` (n = 28):**
  - `label_value`: missing in **28/28 (100%)**
  - `endpoint_name` & `endpoint_definition`: missing in **28/28 (100%)**
  - `evidence_type` & `evidence_quality`: missing in **28/28 (100%)**
  - `patient_group_id`: missing in **28/28 (100%)**
  - `scientific_review_reference`: missing in **28/28 (100%)** (`scientific_review_status = PENDING_REVIEW` for 28/28)
  - `provenance_status`: `UNVERIFIED` for **28/28 (100%)**
  - `evidence_date` (full ISO `YYYY-MM-DD`): missing or partial in **26/28 (92.9%)**
  - `evidence_identifier` (e.g., `NCT` ID): missing in **12/28 (42.9%)**
  - `study_group_id`: missing in **12/28 (42.9%)**
- **Heterogeneous and unharmonized source quality (`clinical_four_indication_draft_v3.csv` / `nsclc_v2_3/clinical_program_evidence.csv`):**
  - Sources mix FDA/NCI regulatory approvals (`amivantamab` EGFR-exon20ins, `zenocutuzumab` NRG1+ fusion), Phase III protocols without results (`rilvegostomig`, `acasunlimab`, `volrustomig` HNSCC, `petosemtamab` HNSCC, `KN046` PDAC), single-arm combination Phase Ib/II trials (`KN046+lenvatinib`, `cadonilimab+lenvatinib`, `cadonilimab+anlotinib`), sponsor futility press releases (`volrustomig` NSCLC, `bintrafusp alfa`), retrospective observational cohorts (`cadonilimab` PDAC, rejected), secondary review citations (`IBI363`, `cibisatamab`), and single company press releases (`opamtistomig` NSCLC/HCC).
  - None of these records share a common prespecified endpoint, comparator, treatment line, biomarker population, or follow-up window.
- **Confidence and quality metadata:** No record carries a validated, harmonized label-confidence score; `source_confidence_assessment` in `data/training/nsclc_v2_3/clinical_program_evidence.csv` explicitly grades *only* whether the source text supports the recorded design/status (`high_for_regulatory_claim_only`, `moderate_peer_review_or_registry_source; efficacy_not_harmonized`, `moderate_for_registered_design_only`, `low_independent_verification_missing`), not comparative efficacy.
- **Target-pair vs. non-pairwise data distinction:** Single-cell expression (`nsclc.h5ad`, `hcc_raw_counts_73589x33694.h5ad`, `hnscc.h5ad`, `pdac_200k.h5ad`), computational Leiden clustering (`clustering_v1/*`), KEGG/Gene2Vec priors, and draft candidate lists (`target_universe_draft_v3.csv`, `pairs_v3_eligible.csv`) measure transcriptomic distribution or biological annotation only. They are not therapeutic outcomes and cannot be converted into positive or negative pairwise training labels.

---

## 6. Data leakage and duplication risks

Even if provisional labels were introduced prematurely, multiple structural leakage and duplication hazards are present in the existing records:

1. **Duplicate `(indication, target_pair)` groups across distinct programs/trials:** In `curated_label_proposal_v1.json`, **6** `(indication, target_pair)` groups appear twice:
   - `NSCLC`: `PDCD1__TIGIT` (2: `rilvegostomig` ARTEMIDE-Lung02 and ARTEMIDE-Lung03), `CTLA4__PDCD1` (2: `volrustomig` discontinued and `cadonilimab+anlotinib`), `CD274__TNFRSF9` (2: `acasunlimab` and ineligible `opamtistomig`).
   - `HCC`: `CTLA4__PDCD1` (2: `cadonilimab+lenvatinib` and `cadonilimab+regorafenib`).
   - `HNSCC`: `CTLA4__PDCD1` (2: `volrustomig` eVOLVE-HNSCC Ph3 and eVOLVE-02 Ph2), `EGFR__LGR5` (2: `petosemtamab` LiGeR-HN1 and LiGeR-HN2).
   Collapsing programs to target pairs creates arbitrary label choice; keeping them separate without program-level features duplicates the identical target-pair feature vector.
2. **Cross-indication pair and source reuse:** `CTLA4__PDCD1` appears 7 times across NSCLC, HCC, PDAC, and HNSCC; `CD274__CTLA4` appears 3 times; `CD274__TNFRSF9` appears 3 times; `ERBB2__ERBB3` appears twice (`zenocutuzumab` NSCLC & PDAC sharing the same FDA/NCI approval source). Three `evidence_source` URLs appear twice across records (`cancer.gov` zenocutuzumab, `frontiersin.org` review, `mykxlg.com` opamtistomig PR).
3. **Insufficient grouping metadata for leakage-safe CV:** `ml/data/pairwise.py`'s `group_split` groups solely by `canonical_pair_id`, which does not isolate shared evidence sources, shared drugs/programs across indications, or repeated studies. Meanwhile, `patient_group_id` is `null` in `28/28` label records and `study_group_id` is missing in `12/28`.
4. **Mirrored comparison leakage risk:** `ml/data/pairwise.py` emits both `(A - B, y)` and `(B - A, 1 - y)` for each comparison. Any split that does not enforce grouping on the unordered comparison/pair/study/source graph risks placing opposite orientations of the same comparison across train and test folds.
5. **Single-cohort feature sharing:** Within each indication's feature store, all candidate target pairs are computed from the **same** scRNA-seq patient cohort (e.g., 11 tumor-bearing / 10 matched normal NSCLC patients in `nsclc_feature_store_v2.json`; 14 HCC patients in `hcc_v2/feature_store.json`), so pair-level holdout does not test generalization across independent patient cohorts.
6. **Target/checkpoint arm confounding:** In `clinical_four_indication_draft_v3.csv`, `PDCD1` or `CD274` appears in most in-scope checkpoint pairs, while approved solid-tumor records (`stage_rank=0`) are confined exclusively to two HER/RTK pairs (`EGFR__MET`, `ERBB2__ERBB3`). In `verified_pairs_inventory.csv`, 8/12 approved pairs share `CD3E` (all out-of-scope hematologic/SCLC/uveal records). A model trained on such data risks learning arm identity or modality/indication artifacts rather than generalizable target-pair biology.

---

## 7. Training suitability assessment

| Modeling / Analytical Paradigm | Supported Today? | Evidence Basis |
|---|---|---|
| **1. Supervised pairwise classification** | **Not supported** | **0** accepted labels, **0** accepted pairwise comparison rows (`nsclc_v2_3/pairwise_comparisons.csv` has 0 rows), **0** negative/inconclusive pairwise comparison outcomes, and **0** validated common endpoints. |
| **2. Pairwise ranking** | **Not supported** | While `ml/data/pairwise.py` and `ml/training/train_pairwise.py` implement difference-vector ranking infrastructure, **0** valid labeled comparisons exist (`NO_DEFENSIBLE_PAIRWISE_ENDPOINT`). Legacy `stage_rank` is a confounded maturity/disposition hybrid; HCC ties at rank 2; HNSCC lacks `safety_score`; PDAC lacks a feature store; and no external evaluation set exists. |
| **3. Evidence-based retrieval without supervised training** | **Partially supported (scoped non-ranking prototype only)** | `rag/` and `data/rag_store/vector_store.json` (9 ingested sources/chunks) support citation-checked retrieval and `POST /api/research` without a trained ML model, and `POST /api/expression-analysis` provides scoped descriptive RNA summaries for NSCLC/HCC. However, the 9-document corpus and 5-query evalset (`docs/rag_retrieval_review.md`) are small development artifacts and do not establish pairwise therapeutic ranking. |
| **4. No defensible baseline training yet** | **Required current posture** | Confirmed across `data/training/nsclc_v2_3/endpoint_assessment.json` (`NO_DEFENSIBLE_PAIRWISE_ENDPOINT`), `docs/task_10d_37b_real_label_curation_report.md` (`LABELS NOT VALIDATED`), `docs/task_10d_38_pairwise_training_feasibility_report.md` (`NO-GO`), and `docs/task_10d_67_four_dataset_scientific_validation_report.md` (`NO-GO`). |

---

## 8. Missing data requirements

Before any baseline supervised pairwise classification or ranking experiment can be defended, all of the following missing data and governance requirements must be satisfied:

1. **Scientific-owner-approved prediction unit and common endpoint protocol:**
   - Decide whether the modeled unit is `(program/regimen, indication)` or `(target_pair, indication)` and define an explicit rule for multi-program pairs and combination regimens (e.g., `cadonilimab + anlotinib`, `KN046 + lenvatinib`).
   - Register a common, scientifically approved endpoint in `EndpointDefinition` (`endpoint_name`, `endpoint_definition`, `scientifically_approved=true`, `approval_reference`) with explicit directionality, population, line of therapy, comparator, follow-up window, and tie/censoring rules. Do not equate development phase or futility discontinuation with a generic ordinal efficacy score.
2. **Provenance-complete, harmonized outcome labels (positive, negative, and tie/inconclusive handling):**
   - Populate `label_value`, `endpoint_name`, `endpoint_definition`, `evidence_type`, `evidence_identifier`, full ISO `YYYY-MM-DD` `evidence_date`, `evidence_quality`, `provenance_status=VERIFIED`, and `scientific_review_reference` for each candidate passing `ml/labels/provenance.py`.
   - Curate genuine **negative / failed / inconclusive** clinical or experimental target-pair outcomes under the *same* endpoint definition (currently 0 exist; one rank-4 NSCLC discontinuation and an excluded trap-fusion discontinuation do not constitute a balanced negative comparison set).
   - Expand sample breadth substantially beyond the current 8–9 distinct in-scope pairs (currently dominated by checkpoint pairs at phases 1–3 and 2 HER-family approvals at rank 0).
3. **Explicit validated pairwise comparison records:**
   - Construct non-empty `PairwiseComparisonRecord` entries passing `ml/labels/comparisons.py` (`validate_pairwise_comparison`), with explicit `direction` (`A_GREATER_THAN_B` or `A_LESS_THAN_B`, retaining `EQUAL` ties without forcing order), compatible populations/datasets, and non-conflicting evidence.
4. **Complete, scientifically validated indication-matched feature stores:**
   - **HNSCC:** Resolve count-vs-log scale, library/fraction provenance (PBL vs CD45+ vs CD45−), and normal-tissue reference so `safety_score` is validly defined rather than `NaN` across all 9 rows.
   - **PDAC:** Complete target-preserving full-gene processing, attach specimen/treatment/tissue crosswalks, define a valid normal-pancreas reference (or formally omit safety with an approved schema), and build a validated feature store.
   - **HCC & NSCLC:** Resolve remaining feature-store and biological validation reviews (`hcc_v2` `review_required` lineage/exclusions; NSCLC `tLung` TME vs malignant specificity and incomplete full-gene reconstruction) and close KEGG pathway gaps (11/64 universe genes currently uncovered in `kegg_hsa_universe.gmt`).
5. **Independence metadata and an external validation cohort:**
   - Populate `study_group_id` and `patient_group_id` (where applicable) so `ml/labels/independence.py` can enforce connected-component grouping across shared pairs, programs, studies, and evidence sources.
   - Stage an **independent, externally sourced outcome-labeled evaluation cohort** (separate clinical studies/trials and/or independent expression cohort) prior to fitting.

---

## 9. Final recommendation

**INSUFFICIENT DATA FOR SUPERVISED PAIRWISE TRAINING.**

- Keep all supervised pairwise model training **paused** (`NO-GO`). Do not run `ml/training/train_pairwise.py` or `ml/evaluation/pilot.py` fitting on legacy `stage_rank`, incomplete feature rows, or unvalidated candidate lists.
- Keep `ml/service/app.py` fail-closed (`503`) for `/predict` and `/rank`, and keep `models/` empty until an approved endpoint, verified outcome dataset, complete feature stores, and independent validation set exist.
- Continue using only non-training, explicitly scoped capabilities where supported: evidence-grounded RAG retrieval (`POST /api/research`, noting its 9-source development corpus boundary) and descriptive RNA profiling (`POST /api/expression-analysis` for NSCLC/HCC within their documented limitations).

---

## 10. Verification and preservation statement

- **Strict dataset boundaries preserved:**
  - **NSCLC:** Biological validation decision unchanged (`NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED` per `docs/task_10d_84_nsclc_final_biological_validation_decision.md`).
  - **HNSCC:** No Task 10D.87 files or results (`docs/task_10d_87_*`, `data/processed/experiments/hnscc_biological_validation_v1/*`) were modified.
  - **HCC:** Biological validation decision unchanged (`PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING` per `docs/task_10d_76_hcc_final_biological_validation_decision.md`).
  - **PDAC:** Biological/scientific validation kept explicitly out of scope.
  - **Four-dataset clustering:** All `clustering_v1` artifacts and `validated_computational` labels preserved untouched.
- **No synthetic data or mutations:** Zero synthetic labels were created, zero canonical datasets/feature stores/labels were altered, no commits or pushes were made, and no secrets/credentials (`.env`) were inspected.
- **Deliverable scope:** Only `docs/task_10d_88a_pairwise_training_data_availability_audit.md` was created.
- **Reproducibility & Git checks:** Record counts and missingness figures were computed directly from inspected repository files in this session. `git diff --check` exited with code `0` (tracked worktree changes preserved untouched).
- **Final `git status --short` (recorded):**

```text
 M frontend/src/App.css
 M frontend/src/App.tsx
?? "-files --others --exclude-standard"
?? build_fast.py
?? build_full.py
?? build_reconstruction_v2.py
?? build_subset.py
?? check_size.py
?? docs/task_10d_67_four_dataset_scientific_validation_report.md
?? docs/task_10d_68_biological_validation_initial_assessment.md
?? docs/task_10d_69_biological_validation_execution_plan.md
?? docs/task_10d_70_hcc_biological_validation_report.md
?? docs/task_10d_71_hcc_independent_validation_report.md
?? docs/task_10d_72_hcc_biological_evidence_audit.md
?? docs/task_10d_73_hcc_final_biological_validation_report.md
?? docs/task_10d_73_hcc_marker_panel_v1.md
?? docs/task_10d_73_hcc_validation_criteria.md
?? docs/task_10d_74_hcc_remaining_limitations_and_review_readiness.md
?? docs/task_10d_75_hcc_qualified_human_scientific_review.md
?? docs/task_10d_76_hcc_final_biological_validation_decision.md
?? docs/task_10d_77_nsclc_biological_validation_initial_assessment.md
?? docs/task_10d_78_nsclc_full_gene_reconstruction_report.md
?? docs/task_10d_78_nsclc_independent_reference_readiness.md
?? docs/task_10d_78_nsclc_marker_panel_v1.md
?? docs/task_10d_78_nsclc_validation_criteria_v1_1.md
?? docs/task_10d_79_nsclc_cluster_classifications.csv
?? docs/task_10d_79_nsclc_local_marker_screening_report.md
?? docs/task_10d_79_nsclc_marker_screening_summary.csv
?? docs/task_10d_79_nsclc_sample_origin_assessment.csv
?? docs/task_10d_83_nsclc_qualified_human_scientific_review.md
?? docs/task_10d_84_nsclc_final_biological_validation_decision.md
?? docs/task_10d_86_hcc_final_biological_validation_and_human_review.md
?? docs/task_10d_87_hnscc_evidence_provenance_inventory.md
?? docs/task_10d_87_hnscc_initial_biological_validation_report.md
?? docs/task_10d_87_hnscc_marker_panel_v1.md
?? docs/task_10d_87_hnscc_metadata_completeness.md
?? docs/task_10d_87_hnscc_validation_criteria_v1.md
?? docs/task_10d_88a_pairwise_training_data_availability_audit.md
?? quick_test.py
?? "tash show --stat --include-untracked stash@{1}"
```
