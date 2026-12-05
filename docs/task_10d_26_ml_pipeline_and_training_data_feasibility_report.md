# Task 10D.26 — Existing ML Pipeline Audit and Training-Data Feasibility

**Assessment date:** 2026-12-05
**Recommendation:** **LEARNING_TASK_REDESIGN_REQUIRED.** No current dataset supports scientifically defensible pairwise XGBoost training. Public external data exist, but the reviewed sources do not provide enough independent, comparable clinical pair labels aligned with current pair-level features.

## Executive summary

The repository contains working ML plumbing: an 11-feature validator, pairwise difference construction, an XGBoost pairwise training CLI, GroupKFold helpers, evaluation utilities, joblib persistence/loading, prediction/ranking functions, FastAPI inference endpoints, and a React ranking view. It contains no current trained model, training endpoint, hyperparameter-search workflow, SHAP implementation, or independent validation cohort.

The main blocker is scientific alignment. The model consumes one vector per target pair and needs a defensible ordering label for distinct pairs in one indication. Current clinical evidence is program/trial-level; repeated programs can share a pair but differ in population, line, combination, comparator and outcomes. Phase, efficacy, safety and discontinuation cannot be collapsed into one rank. Public trial records and papers mostly provide program-level or aggregate outcomes, not comparable patient-linked expression/response data across many target pairs.

A public ex vivo study, GSE208113, tests two PD-1 bispecifics in human tumor suspensions and includes single-cell data for four tumor samples. It is a candidate for a narrower ex vivo response task, but two pair identities and four single-cell donor samples cannot support leakage-safe grouped evaluation or clinical efficacy claims.

**Do not train now.** First select a prediction unit and endpoint. If the goal is clinical response prediction, the task needs patient-by-treatment observations with matched baseline features and harmonized outcomes, rather than target-pair-only features labeled by trial phase.

## Prior reports and current artifacts

All requested reports were present and reviewed:

- docs/task_10d_14_four_dataset_training_readiness_gate.md
- docs/task_10d_15_ml_pipeline_implementation_progress.md
- docs/task_10d_16_scientific_remediation_progress.md
- docs/task_10d_19_nsclc_feature_generation_report.md
- docs/task_10d_20_nsclc_pairwise_training_dataset_report.md
- docs/task_10d_21_nsclc_primary_source_adjudication.md
- docs/task_10d_22_pdac_scientific_remediation_report.md
- docs/task_10d_23_hnscc_scientific_remediation_report.md
- docs/task_10d_24_hcc_scientific_remediation_report.md
- docs/task_10d_25_final_four_dataset_readiness_assessment.md

Current files were checked directly:

- data/training/nsclc_v2_3/endpoint_assessment.json records no labels; dataset_schema.json has row_count 0 and NO_DEFENSIBLE_PAIRWISE_ENDPOINT; pairwise_comparisons.csv has zero rows.
- data/features/nsclc_v2 contains eight candidate feature rows and no clinical labels.
- PDAC has no precomputed or v2 feature store.
- All nine HNSCC legacy rows lack safety_score.
- HCC v2 has nine candidate rows, hash/config/crosswalk provenance, ten patient-pair exclusions, and manifest status feature REVIEW_REQUIRED / training BLOCKED.
- The backend store configuration still points at data/precomputed_features_*.json; the versioned NSCLC/HCC stores are not the store currently selected by that loader.

## Existing ML implementation inventory

| Component | Implemented | Incomplete or unverified |
|---|---|---|
| Feature validation | ml/data/pairwise.py checks finite numeric values, canonical feature order when supplied, rank validity, indication metadata, pair IDs and duplicate rows. Missing features are rejected; no imputation. | Numeric validation does not validate biology, provenance or endpoint consistency. |
| Pairwise builder | Forms within-indication X_i−X_j difference rows, skips ties and same-pair comparisons, rejects repeated canonical pair rows, and emits mirrored orientations. | The builder treats stage_rank as an ordinal input; it cannot decide what the rank means. Conflicting program resolution is upstream. |
| XGBoost training | ml/training/train_pairwise.py fits XGBClassifier on difference rows through train_pairwise_df. ml/training/train_xgboost.py has pointwise training. Seeds and fixed defaults are present. | No valid current table. Pairwise fit rejects zero comparisons but does not enforce a scientifically meaningful number of independent groups, endpoint quality or patient/program separation. |
| Training service | Local Python CLI/helper, separate from inference. | No FastAPI training job endpoint, experiment registry or approval workflow. |
| Grouped splitting | group_split and cross_validate use GroupKFold and reject absent groups or too many folds. ml/evaluation/pilot.py plans indication-specific pair-group folds and checks target-pair overlap. | It protects only the group supplied. Current group is generally target pair, not patient, program or trial. No full train/validation/test or nested tuning design; patient-level features are not re-computed per fold. |
| Hyperparameter selection | Pairwise training uses train_xgboost.DEFAULT_PARAMS unless caller supplies overrides. | No search, nested tuning or predeclared selection method. Fixed defaults do not establish suitability. |
| Evaluation | Generic AUC/classification and NDCG/MRR helpers plus an exploratory grouped pairwise concordance routine exist. | No current model is evaluated, no external cohort exists. Cross-validation can produce single-class folds/NaN AUC. The pilot routine fits XGBoost if called; it was not run. |
| Persistence/loading | joblib save/load; inference validates feature names/count and pairwise reference vector. | Bundle metadata does not require validated training data, endpoint version, evaluation state or external validation. save_artifact writes to the target path and may replace it; not invoked here. |
| Explainability | ml/explainability/feature_importance.py returns native XGBoost weight/gain or sklearn feature_importances_. | No SHAP import, explainer, calculation or validation implementation was found under ml. Native gain/weight is not SHAP. |
| FastAPI ML service | /health, /predict, /rank; fail-closed indication checks and structured errors. No train route. | Health equates artifact path existence with model_loaded/ready; model compatibility is checked only when inference loads the artifact. |
| React Model Evaluation | frontend/src/pages/ModelEvaluation.tsx submits candidate pairs to the ranking endpoint, displays scores and backend errors. | This is an inference/ranking form, not a training, validation or model-evaluation workflow. |

The existing tests/ml/test_ml.py::test_training_prediction_ranking_eval fits pointwise and pairwise XGBoost models on synthetic fixtures. It was excluded because this task forbids training. Consequently this task does not claim that a newly trained model works end to end.

## Minimum training-data requirements

### Contract imposed by code

A current-model training table requires:

- The exact canonical feature order from feature_engineering/feature_schema.py: target_activity_1, target_activity_2, single_ratio_max, single_ratio_min, double_positive, safety_score, pathway_similarity, pathway_shared_count, gene_embedding_similarity, gene_embedding_distance, pearson_correlation.
- One complete finite feature vector per canonical target pair and one indication scope. Missing/non-finite values are rejected, not imputed.
- A finite integer rank in rank_col (normally stage_rank), target1/target2 or canonical pair_id, and indication/indication_scope.
- At least two distinct pairs in one indication with unequal labels to generate one comparison. The builder mirrors it into two dependent orientations; this is a software minimum only, not an adequate study.
- An approved outcome definition and label policy. “Lower rank wins” is a code convention; the scientific meaning must be defined externally.
- Provenance: pair identity; program/trial IDs; source URLs and retrieval/cutoff date; indication/subgroup; endpoint/comparator/population/treatment context; source quality and adjudication; feature-store version/hash; expression input hash, preprocessing, masks, aggregation; patient/sample group; exclusions and missingness.

Ties produce no comparison. Same-pair programs are not independent pair examples. Compatible repeat records can share one pair group only if their label is justified; preserve program identities. Conflicting ranks cannot be settled by arbitrary rank selection—exclude pending adjudication or change the prediction unit and add justified program-context data. The current builder only compares within an indication.

Mirrored orientations must stay in one fold. Comparisons that reuse a pair also reuse evidence. A random oriented-row split leaks mirrors; pair-group splitting does not remove shared-patient or shared-trial leakage unless those are separately grouped.

### Minimum groups: code mechanics versus science

There is **no code-defined statistically adequate minimum**:

- Two distinct unequal-rank rows can technically make one comparison/two orientations. That cannot support meaningful validation.
- group_split and cross_validate default to five folds and require at least five distinct caller-supplied groups.
- ml/evaluation/pilot.py defaults to four folds and cannot plan four folds from fewer than four attached pair groups; it can still mark folds with zero held-out contrasts not estimable.

For K-fold evaluation to be informative, each test fold needs at least one valid unequal-label comparison, and each training fold needs valid comparisons containing both orientations/classes. Group count alone does not guarantee this because the split is not stratified by clinical rank. An independent test cohort needs further disjoint groups. The actual requirement depends on endpoint, rank distribution, prediction unit and split design; no arbitrary sample cutoff is asserted.

## Four-dataset findings

| Indication | Feature generation | Labels/comparisons | Independent evaluation | Feasibility |
|---|---|---|---|---|
| NSCLC — GSE131907 | Versioned v2 normalized matrix and eight candidate feature rows exist. Tumor uses tLung, matched distant-normal is separate. The 22 specimens map to 12 people; cell identities were not independently marker-validated. | Latest v2.3 has 15 program records and 8 eligible canonical pairs for review, but no approved ordinal/binary endpoint; zero pairwise rows. The earlier 14 phase/discontinuation-rank contrasts are superseded and are not validated efficacy comparisons. | Zero independent comparison groups; feature rows share one cohort; no external evaluation set. | **Not trainable.** Features do not remedy absent labels/evaluation. |
| PDAC — GSE205013 | Raw and normalized/HVG artifacts exist and a target-preserving path is implemented, but no validated store exists. Five target symbols map in archive; only CTLA4 remains in the active 2,000-HVG matrix. Sample/tissue/treatment manifest and cell annotations are incomplete. | Two eligible programs/pairs have development ranks 0 and 1, not a common efficacy label. No feature attachment or pairwise table. | 27 candidate patient groups but no approved sample manifest/features; only two pairs and no external set. | **Not trainable.** |
| HNSCC — GSE164690 | Nine legacy rows all miss safety_score. Leiden IDs are not validated cell populations; legacy feature matrix is raw UMI, PBL/tissue fractions are not filtered; no normal head-and-neck reference. | Four eligible program rows across two pairs: PDCD1–CTLA4 conflicts; EGFR–LGR5 ties. No valid feature-backed comparison. | 18 case groups are identifiable, but no case-level feature/label data. | **Not trainable.** |
| HCC — GSE156625 | Versioned v2 store has nine finite feature candidates with hashes/config/crosswalk. Ten patient-pair exclusions and variable coverage remain; source lineages are broad and selected-population meaning needs review. | Two eligible pairs, both rank 2; zero contrasts. Stage is not comparative efficacy. | 14 HCC groups, but feature candidates aggregate patients at pair level; no valid label groups or external dataset. | **Not trainable.** |

No dataset passes the essential feature, label, independent-group, leakage and evaluation criteria.

## External evidence investigation

This was a targeted source review, not a systematic search. No large dataset was downloaded.

| Source | Access and content | Pairwise-label fit and provenance | Reuse and additional validation |
|---|---|---|---|
| ClinicalTrials.gov API v2 and study records (examples among project records: NCT04542837, NCT05149326, NCT06496178) | Public API/downloads expose posted study records and results where available. [Official API/download guide](https://clinicaltrials.gov/data-api/how-download-study-records) | Useful for program/trial identity, design, status and aggregate outcomes. It does not generally provide patient-linked baseline single-cell expression. Cross-trial outcomes vary by population, regimen, line, comparator, follow-up and endpoint, so registry records do not themselves define comparable pair labels. | Public at no charge under terms requiring source attribution, processing date and disclosure of changes; some material may have third-party rights. [Terms and conditions](https://clinicaltrials.gov/terms-conditions). Recheck each record at extraction and independently adjudicate endpoints. |
| KN046 + lenvatinib HCC Phase II, NCT04542837 | Primary report includes 55 participants and aggregate response, survival and safety outcomes. [Primary trial paper](https://www.nature.com/articles/s41467-025-56537-y) | One CD274–CTLA4 program in a specified combination/setting. No other-pair comparator or patient-level scRNA predictor is provided by the aggregate paper; cannot label a target-pair ranking alone. | Paper is accessible; underlying participant data and paper text/figure reuse have separate terms. Extract protocol, endpoint, analysis population and cutoff reproducibly. |
| Ex vivo tumor study GSE208113: PD-1–TIM-3 and PD-1–LAG-3 | Open GEO raw/aligned sequencing and primary study report. It studies 21 tumor suspensions functionally; single-cell libraries cover four tumor samples across treatments/time points, with one planned sample failed. [GEO GSE208113](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE208113), [primary JITC article](https://jitc.bmj.com/content/10/11/e005548) | Offers repeated ex vivo treatment/readout observations and sample IDs; within-suspension comparisons of defined activation/cytokine readouts may be feasible. It is not clinical efficacy, has two pair identities and four scRNA donors, so it cannot support pair-held-out validation alone. | NCBI states no restrictions on GEO data use/distribution, but submitter/publisher rights may apply. [GEO disclaimer](https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html). Verify supplementary treatment/readout tables, data mapping, author terms and consent scope. |
| Other GEO tumor-expression series, including the four project accessions | Public expression/annotation datasets can help estimate or replicate features after harmonization. | Expression-only data do not label bispecific clinical outcomes. They cannot independently validate an efficacy ranking without matching outcomes. | Check accession-specific rights, cite original studies, and harmonize tissue, assay, population, patient grouping and units before reuse. |

No reviewed external source combines multiple independent target pairs, a common endpoint, patient-linked baseline tumor features, program provenance, and enough independent groups for held-out evaluation. Sponsor-held patient-level data could be requested conditionally through study-specific access processes, but access, rights, linkage and availability are unverified. Do not assume an individual-patient dataset exists or can be joined.

## Training-strategy comparison

| Option | Feasibility | Data/effort | Evaluation | Decision/risk |
|---|---|---|---|---|
| A. Train on all four current datasets | Not feasible. | Would require four valid stores and harmonized endpoint/group schemas; feature spaces and populations differ. | No external cohort; current labels/comparisons fail. | Reject: pooling would mix indication-specific biology and clinical contexts. |
| B. Train on a current-data subset | Not feasible under current labels. | NSCLC/HCC candidate features exist, but endpoint and feature interpretation review remains. | No valid pair contrasts or external evaluation. | Reject: selecting the “best available” rows does not create labels. |
| C. Obtain external evidence | Potentially useful only after defining the task. | Curate primary clinical records and seek patient-level molecular/outcome data, or collect controlled ex vivo treatment/readouts. | Public GSE208113 alone has too few pair and donor groups; clinical IPD access is conditional. | External data are likely needed for clinical response, but do not resolve the current unit/endpoint mismatch on their own. |
| D. Redesign the learning task | **Required first.** | Scientific owner must choose: program maturity with program-context features (not efficacy); patient-by-treatment response with patient-specific baseline features and a fixed clinical endpoint; or ex vivo response using controlled same-donor contrasts and assay outcomes. | Groups must match the intended generalization unit: program/trial, patient or donor/experiment. | Recommended: aligns the prediction unit and labels rather than forcing incomparable phase/outcome labels into a target-pair ranking. |

## Application integration audit

- **No model / all indications blocked:** models/xgb_pairwise_v1.pkl is absent. Both ML service and backend gate all four indications and return structured 503 errors; ranking/analysis pages display error codes/messages. This is fail-closed.
- **Health status:** ml/service/app.py reports model_loaded/ready from path existence. A corrupt or incompatible file may be called ready before inference loading rejects it. Distinguish file presence, successful load and scientific approval.
- **“Model Evaluation” UI:** the page submits ranking requests; it does not fit, validate or report model metrics. The overview chart contains illustrative values including XGBoost and labels them “Illustrative values — not project results”; keep that caveat prominent.
- **One future ready indication:** readiness blockers are hard-coded, not driven by one evidence-backed per-indication lifecycle. A future gate release must be scope-specific and auditable.
- **Trained but not independently evaluated:** the bundle and health response do not encode a trained-but-unvalidated state. Do not serve a model merely because it loads; require endpoint, indication, cohort, feature schema, artifact hash, internal/external evaluation and approval metadata.
- **Provenance:** backend store summaries read legacy data/precomputed_features_*.json, not versioned NSCLC/HCC candidate packages. UI focuses on complete row counts/missing names and partial review reasons; it omits matrix scale, tissue masks, patient aggregation, exclusions and clinical comparison readiness. Numeric legacy completeness can therefore coexist with BLOCKED scientific readiness.
- **Research reports:** saved RAG and ML-analysis reports are separate workflows; source/citation validation and fixture labeling exist, but reports are not model validation. Historical reports must not be presented as current results.

No application behavior was changed.

## Final recommendation

**LEARNING_TASK_REDESIGN_REQUIRED**

The present prediction unit is a target pair, while its candidate labels belong to clinical programs/trials. Repeated programs sharing one pair duplicate feature vectors or conflict, and there is no approved common clinical endpoint. Latest NSCLC adjudication yields zero comparisons; other indications lack defensible feature-backed contrasts. No independent evaluation design is possible.

Next, have the scientific owner choose and approve the prediction unit, endpoint, comparator, population, timepoint, cutoff, and evidence policy. Then identify sources at that unit and define the independence group and held-out design before constructing a new training table. For a clinical-response objective, obtain appropriately linked patient-level baseline molecular data and response outcomes under verified access/use terms. For an ex vivo objective, audit GSE208113 supplementary records and seek independent same-assay donors/cohorts; do not label it clinical efficacy. Reassess readiness before any separate training approval.

## Tests and validation

Completed:

- python -m pytest -q tests/ml/test_evaluation.py tests/ml/test_ml_api_validation.py tests/ml/test_nsclc_pairwise_dataset.py backend/tests/test_dataset_metadata.py backend/tests/test_feature_store_integration.py — **90 passed, 1 warning**. Warning: scikit-learn single-label confusion-matrix test fixture. No skips/failures reported.
- npm run test:api — **19 passed**, zero failures/skips.
- Artifact inspection confirmed zero rows in NSCLC v2.3 pairwise_comparisons.csv, absent PDAC store, nine HNSCC rows missing safety_score, HCC v2 feature REVIEW_REQUIRED/training BLOCKED, and absent default model artifact.
- SHAP source inspection found no SHAP implementation under ml; current explainability is native feature importance.
- git diff --check — passed. Pre-existing LF-to-CRLF notices were printed for modified files; no whitespace errors were reported.

Not run by design:

- tests/ml/test_ml.py::test_training_prediction_ranking_eval: it fits synthetic pointwise and pairwise XGBoost models.
- ml.evaluation.pilot.run_grouped_evaluation: it fits XGBoost; no valid current training data exists.
- No training, prediction, ranking, evaluation metric, or SHAP execution was performed.

No raw/processed datasets, feature stores, checkpoints, model artifacts, clinical labels, source/application code, databases, or Docker volumes were modified. Only this report was added. Existing uncommitted changes were preserved; no commit or push was made.

