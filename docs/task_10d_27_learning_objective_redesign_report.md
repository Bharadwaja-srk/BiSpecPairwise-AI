# Task 10D.27 — Scientific Learning Objective Redesign and ML Architecture Decision

**Decision:** `NON_ML_ANALYTICAL_OBJECTIVE_RECOMMENDED`
**Scope:** Learning objective and architecture decision only. No application, dataset, feature store, or model changes were made.

## 1. Executive decision

The project should not currently train or serve an XGBoost model that ranks bispecific target pairs by clinical success, efficacy, safety, or development maturity. Task 10D.25 found all four indications blocked for training: NSCLC has no approved endpoint and zero current comparisons; PDAC has no validated feature store or reviewed sample/population manifest; HNSCC has invalid/incomplete legacy feature attachments and unresolved pair labels; HCC has two equal-rank pairs and no contrasts. No independent feature-and-label evaluation set is staged.

For the next scientific objective, use a **non-ML, descriptive target-pair expression characterization**. Report the components separately: target expression and same-cell co-expression/coverage in a source-validated population, and tumor-versus-reference expression contrasts only when suitable matched populations and provenance exist. These are transcriptomic measurements. They are not a composite therapeutic ranking, clinical efficacy estimate, antibody synergy estimate, or validated safety score. A result may be unavailable for a dataset or population whose annotation or provenance gate has not passed.

**XGBoost remains scientifically inappropriate for this objective at present.** The current supervised labels do not represent this descriptive question, and expression-only data provide no target for supervised learning. Pairwise infrastructure remains reusable if a future, separate, evidence-backed ranking endpoint and adequate independent groups are established.

## 2. Original learning objective and why it is unsupported

The implemented pairwise path expects a row for a target pair with the canonical 11-feature vector, an indication, pair identity, and integer `stage_rank`. `ml/data/pairwise.py::build_pairwise` compares distinct pairs only within an indication, drops ties, and labels the more advanced pair as the winner (`rank1 < rank2`). Each comparison is emitted in two mirrored orientations. The conceptual training example is therefore a **comparison between two target-pair feature vectors**; its label encodes which one has the lower (more advanced) development-stage rank. It does not encode patient response to a therapy.

The intended user-facing goal has been to rank candidate bispecific target pairs. In the current implementation, training rows use clinical program/pair evidence as a proxy label, while feature rows describe expression and other biological properties. The prediction score from the existing inference path is a model score relative to its trained reference vector; it is not a calibrated probability of response, efficacy, safety, or clinical success. Development phase, discontinuation, clinical efficacy, biological compatibility, and safety are different outcomes and cannot be merged into one ordinal label without an independently justified endpoint policy.

The latest evidence rules out training this objective now:

- NSCLC Task 10D.21/10D.25 assigns no common endpoint labels to the latest v2.3 package; it contains zero pairwise comparisons. Older phase/disposition comparisons are superseded and are not validated efficacy contrasts.
- PDAC has no validated feature attachments or reviewed clinical endpoint; two different program-stage records do not define an efficacy target.
- HNSCC has a conflicting same-pair clinical rank and a separate equal-rank pair; the legacy feature rows are not scientifically valid attachments.
- HCC has two eligible distinct pair groups, both at rank 2, hence no unequal-rank comparison; pair features are cohort summaries.
- None has a separately staged, independent evaluation cohort with harmonized features and labels.

Pair-group splitting protects only the supplied target-pair identity. It cannot fix endpoint mismatch, turn mirrored rows into independent observations, or remove patient/trial leakage if those units are not represented and grouped. The number of cell rows or repeated programs does not increase the number of independent target-pair groups.

## 3. Alternative objective assessment

### A. Biological target-pair expression compatibility

**Question:** Are both target transcripts expressed in a specified biological population, and what expression/coverage patterns are observed? A defensible report would show each target and their overlap separately, by validated population and biological sample. It should not equate expression with antibody binding, functional compatibility, co-engagement, or therapeutic benefit.

**Inputs and reference standard:** Full-gene expression at a documented scale, validated tissue and cell-population annotations, sample/patient crosswalk, and explicit cell-inclusion and aggregation rules. No clinical label is required for a descriptive analysis. Assay-level validation could use flow cytometry, IHC, or another relevant surface-protein assay.

**Current support:** Some versioned candidate expression artifacts exist for NSCLC and HCC, but NSCLC cell identities remain unvalidated and HCC population meaning/coverage remains under review. PDAC lacks a validated feature store and reviewed cell annotations; HNSCC's legacy scale and Leiden populations are invalid for accepted features. Thus this is a viable *kind* of analysis but must be population-gated per indication.

**Validation and interpretation:** Recompute per independent patient/sample (not per cell as independent n), show distributions/coverage and threshold sensitivity, and replicate in independent cohorts or relevant protein assays. It describes transcript prevalence/abundance in the assayed material only.

**Limitations:** Sparse transcript detection, dissociation/capture effects, RNA-protein discordance, malignant-versus-nonmalignant ambiguity, and selected populations can affect results. There is no current supervised label or justification for XGBoost or the pairwise builder.

### B. Tumor-versus-normal expression selectivity

**Question:** Is a target's measured RNA abundance different between a defined tumor population and an appropriate reference population? For a pair, report both targets' contrasts separately.

**Inputs and standard:** Appropriately paired or otherwise justified tumor and reference specimens, validated tissue identity, comparable assay/preprocessing, patient/specimen crosswalk, and patient-level contrast. No clinical label is needed. A normal transcript contrast must not be called toxicity or safety.

**Current support:** NSCLC and HCC contain separated candidate tumor/reference inputs, but the reference and population interpretations still have scientific limits. PDAC has no validated normal-pancreas reference staged. HNSCC peripheral blood cells are not a normal head-and-neck tissue reference. Therefore coverage is insufficient for a shared four-indication selectivity score.

**Validation and interpretation:** Paired patient-level analysis, independent tissue cohorts, assay harmonization, and relevant protein/tissue validation. The result is a transcriptomic contrast for the sampled populations, not an estimate of normal-organ toxicity or therapeutic window.

**Limitations:** Adjacent normal tissue can be field-affected; cohort and platform differences can dominate; transcript abundance alone does not establish protein availability or harm. No current supervised label or pairwise-XGBoost fit is justified.

### C. Cell-population co-expression and coverage analysis

**Question:** Within a specific, validated cell population, what fraction of cells/samples express each target and both targets, and how consistently is that pattern seen across patients?

**Inputs and standard:** Source-validated population labels, full-gene matrix at known scale, pair of targets, documented detection thresholds, specimen/patient mapping, and per-patient summaries. Labels are not required for descriptive reporting. The independent biological unit is patient/specimen, not cell.

**Current support:** The existing feature code includes target activity and double-positive calculations, and NSCLC/HCC versioned candidates include population-oriented computations. These components can be reused only after each population and sample unit passes the relevant provenance gate. PDAC/HNSCC do not currently meet that bar.

**Validation and interpretation:** Validate annotations using source labels/markers and, where relevant, orthogonal assays. Summarize patient-level prevalence/coverage, uncertainty, and threshold sensitivity; replicate in an independent cohort. The result reports cell-level co-detection under a measurement rule, not dual-target engagement, synergy, or patient response.

**Limitations:** Threshold choice and dropout affect co-expression; broad or mixed populations obscure biology; cell counts can create false precision if treated as independent samples. It requires no classifier and is the best-aligned descriptive question for the existing expression pipeline, subject to annotation gates.

### D. Literature-evidence-based target-pair evidence classification

**Question:** What kind and strength of published evidence exists for a named target pair, program, indication, or endpoint (for example, preclinical mechanism, ex vivo response, trial phase, posted clinical outcome)?

**Inputs and standard:** A versioned evidence taxonomy, program-level identity, claim-level source passages/links and retrieval date, evidence-quality criteria, and expert-adjudicated labels with disagreement resolution. RAG retrieval can locate evidence but does not create a gold-standard label.

**Current support:** The application has a RAG/research-report workflow and clinical program records, so source-linked evidence display is feasible. The records are heterogeneous and no adjudicated document/program classification dataset has been established.

**Validation and interpretation:** Double-adjudicated held-out claims or programs, grouped so passages from the same source/trial do not leak across folds; measure agreement and task-appropriate classification performance after the taxonomy is locked. The result describes evidence category/strength, not biological suitability or clinical benefit.

**Limitations:** Publication and reporting bias, changing records, ambiguous program identity, and source-level leakage. XGBoost on tabular labels is not presently justified; a transparent rule-based evidence register/RAG interface is preferable until a curated corpus exists. The current pairwise builder is incompatible with this label structure.

### E. Pairwise ranking using independent external evidence

**Question:** Under a predeclared, common endpoint and indication/population, which target-pair program has better independently measured outcomes?

**Inputs and standard:** Explicit prediction unit (pair, program, trial, or patient), endpoint/timepoint/comparator/population, primary-source adjudication, comparable outcome evidence, feature provenance, and enough independent groups to reserve grouped development and untouched evaluation sets. For a clinical-response predictor, baseline patient-level molecular features must link lawfully and reliably to clinical outcomes.

**Current support:** No reviewed dataset provides multiple independent target pairs with comparable patient-linked baseline expression and clinical outcomes. ClinicalTrials.gov reports are at program/trial level and heterogeneous. GSE208113 is an ex vivo study of two pairs in four single-cell donors, not a clinical outcome set. Thus the current pairwise dataset does not support this design.

**Validation and interpretation:** Group by the unit of generalization (at least program/trial and patient as appropriate), keep all mirrored orientations and related records together, predefine a held-out external cohort, and evaluate the prespecified endpoint. Only then might pairwise XGBoost be considered. It would estimate performance on that endpoint and population, not universal pair quality.

**Limitations:** Confounding across trials/programs, small numbers of independent pairs, outcomes not attributable to a target pair alone, and risk of patient/trial/pair leakage. No arbitrary minimum number of rows substitutes for independent groups or evaluable comparisons.

## 4. GSE208113 investigation

The primary report is Natoli et al., *Journal for ImmunoTherapy of Cancer* (2022), “Deciphering molecular and cellular ex vivo responses to bispecific antibodies PD1-TIM3 and PD1-LAG3 in human tumors,” DOI [10.1136/jitc-2022-005548](https://jitc.bmj.com/content/10/11/e005548). Raw and aligned sequence data are indexed as [GEO GSE208113](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE208113). The review used the paper and accession page references; no files were downloaded.

The study screened **21 tumor single-cell suspensions** from 19 tumor resections and two pleural effusions using ex vivo PD1-TIM3, PD1-LAG3, anti-PD-1, or isotype treatment. Response in that screening assay was defined by IFN-γ secretion relative to isotype (at least twofold), with CD25/Ki67 flow measurements as activation/proliferation readouts. The in-depth single-cell experiment focused on four samples/patients functionally responsive to the treatments: BS558, BS1014, BS1030, and BS1036. CD45-positive tumor-infiltrating immune cells were measured after 48 and 96 hours under treatment/control conditions using 10x Genomics 3′ scRNA-seq; CITE-seq added nine immune lineage markers. The paper reports 31 scRNA-seq samples/libraries after one sample failed, and 246,996 retained cells. Its analysis normalized to counts per 10,000 (cp10k), aggregated by cell type for pseudobulk analyses, and performed patient-specific processing before integrating. The authors also measured baseline PD-1, TIM-3 and LAG-3 by flow cytometry on T cells.

**Independent-unit conclusion:** the 31 libraries are repeated within-donor treatment/timepoint observations, not 31 independent biological patients. The scRNA-seq donor-level biological n is four, selected for ex vivo responsiveness. The 21-suspension screening set is not equivalent to 21 scRNA donors or to 21 clinical outcome observations; one pleural-effusion sample was excluded from the detailed responsive analysis for sample-preparation differences. Any reanalysis must map each library to source sample, donor, treatment, timepoint, and control, and split/aggregate at donor level.

**What the data can support:** a tightly scoped, exploratory within-donor description of ex vivo perturbation-associated transcriptional and cell-population changes for PD1-TIM3 and PD1-LAG3 under the reported assay conditions. The two target pairs are measured in the context of treatment, with RNA expression data and flow-based receptor/proliferation/activation measures; the CITE-seq panel described by the paper is nine lineage markers, so it must not be assumed to directly validate target surface abundance. The paper's own flow measurements offer orthogonal phenotype evidence, subject to retrieving and mapping the source tables.

**What it cannot support:** a general target-pair ranking model, pair-held-out validation (only two pair identities), an efficacy predictor trained on four selected responder donors, or clinical efficacy labels. These are ex vivo pharmacodynamic measurements, not randomized clinical outcomes. A candidate ex vivo supervised task would require the complete donor-treatment-control crosswalk, a fixed assay endpoint, all eligible donors (including nonresponders for generalization), a prespecified analysis, and independent same-assay donors/cohorts. GSE208113 alone cannot establish external generalization.

## 5. Objective comparison matrix

| Candidate | Scientific defensibility now | Data/label availability | Independent validation | Existing feature compatibility | XGBoost fit | Current pairwise-builder fit |
|---|---|---|---|---|---|---|
| A. Expression compatibility | Descriptive only; gated by population validity | Partial expression candidates; no supervised labels required | Possible with independent cohorts and protein assays | High after provenance/annotation review | No current reason to use supervised XGBoost | No; no comparison outcome |
| B. Tumor/normal selectivity | Descriptive transcript contrast, not safety | Some matched candidates; normal reference missing/unsuitable in PDAC/HNSCC | Possible with matched, independent tissue cohorts and orthogonal assays | Moderate; requires validated tissue masks and matched units | No current reason; no supervised labels | No |
| C. Cell-population co-expression/coverage | Strongest near-term analytical objective, only for validated populations | Feature calculations exist; population readiness varies by indication | Possible at patient-level with independent cohort/assay checks | High after annotation gates | No; descriptive reporting is more interpretable | No |
| D. Literature evidence classification | Defensible after taxonomy and adjudicated corpus exist | RAG/program sources exist; no gold labels | Possible with source/program-held-out adjudicated corpus | Low; distinct from expression feature schema | Not yet; possibly later if a corpus and label task warrant it | No; wrong label unit |
| E. External-evidence pairwise ranking | Potentially defensible only after endpoint and unit are fixed | No suitable present label/feature cohort | Not feasible with current artifacts; requires independent programs and/or linked patient data | Moderate/high after major data work | Possible in principle, not now | Mechanically yes, scientifically no at present |

## 6. Recommended objective and architecture decision

### Selected decision

`NON_ML_ANALYTICAL_OBJECTIVE_RECOMMENDED`

Define the primary near-term result as **source-validated, patient-replicated target-pair expression characterization**. For every result, display the component measurements separately: per-target abundance/prevalence, same-cell co-expression or coverage in the named population, and (where valid matched reference tissue exists) each target's tumor/reference transcript contrast. Do not combine the components into a single learned or unvalidated “best pair” score. Do not label these values efficacy, synergy, safety, or clinical probability. Omit a component or mark it unavailable when its source population, matrix, reference or provenance gate fails.

This recommendation selects a non-ML analytical objective; it does not declare any of the four indications fully feature-ready. NSCLC and HCC candidate artifacts need the specific reviews described in Task 10D.25; PDAC and HNSCC need additional source/annotation/feature remediation. GSE208113 is an exploratory perturbation resource, not a shortcut around those gates.

### Existing components that can be reused without changing their scientific meaning

- The existing dataset and versioned-artifact/manifests can supply expression matrices, target mappings, sample crosswalks, exclusions and reproducibility records after their indication-specific gates pass.
- `feature_engineering/biological_features/target_activity.py` and `double_positive.py` can be reused as calculation components only with explicit population masks, documented scale/threshold, and patient/sample aggregation. Their outputs must remain descriptive.
- `feature_engineering/feature_schema.py` and its 11-feature schema can be referenced for model compatibility, but the schema must not force incomplete or scientifically invalid fields into the analytical report. In particular, the existing expression-derived `safety_score` must not be presented as clinical safety; a tumor/reference transcript contrast should have its own name, units, reference, and provenance.
- Existing RAG and research-report workflows can provide source-linked literature context. They remain separate from computed expression measurements and do not create labels or validate an expression result.
- The clinical program records and trial-source links can remain a separate evidence view, keyed by program/trial and target-pair identity. They must not be silently converted into expression or efficacy labels.
- Existing FastAPI/React structure, database persistence patterns, and readiness gates can be retained. The current model route should remain fail-closed until a future supervised task passes its own readiness and evaluation gate.

### Minimum future application changes (not implemented here)

1. Introduce a typed analytical-result contract carrying indication, pair, population, tissue, matrix/normalization, threshold, patient/specimen aggregation, units, artifact version/hash, source citations, exclusions, and component availability.
2. Expose descriptive measurements through an analytical endpoint/store path distinct from `/predict` and `/rank`; never route those measurements through model-score fields.
3. Present expression analysis, literature evidence, clinical program evidence, and any future ML prediction as four distinct result types with separate provenance and explanatory copy.
4. Show per-indication feature/annotation/reference readiness and unavailable reasons before presenting any expression-derived result. Keep the existing model area explicit that no validated model is available until gate metadata says otherwise.
5. Add contract tests that reject missing provenance, mismatched tissue/population labels, unvalidated safety terminology, and attempted conversion of an analytical component into a clinical probability.

## 7. Data and validation required before implementation or later ML

For the recommended expression-analysis layer:

- Approve source-specific sample/patient crosswalks and cell inclusion rules, including independent validation of biological population labels and tumor/reference identity.
- Record the actual matrix and transformations (raw counts versus normalized/log scale), gene-symbol map, target coverage, assay and artifact hashes. Do not compare values across incompatible scales.
- Specify the patient/specimen as the biological unit. Report patient-level summaries; avoid cell-level pseudo-replication. Keep tumor and reference populations separate.
- Lock co-expression thresholds and show sensitivity; preserve missingness/exclusions rather than imputing biological absence. Validate selected RNA findings against independent cohort or relevant protein assay where available.
- For tumor/reference expression, require a source-justified matched reference and paired patient analysis. Call it transcriptomic selectivity only.

For any later supervised objective:

- First approve the prediction unit, target population, intervention/program context, endpoint, comparator, timepoint, censoring/cutoff, label adjudication and intended generalization claim.
- Source enough independent labeled groups at that unit, with complete versioned features linked without ambiguity. Program maturity, trial outcome, ex vivo response and expression compatibility must remain distinct targets.
- Prespecify grouped train/validation/test logic that holds out the relevant patient, donor, trial/program and target-pair groups. Preserve mirrored comparisons within folds; calculate features inside folds if they use outcome-linked patient data.
- Require an untouched independent evaluation cohort and an evaluation plan appropriate to the endpoint before model fit. Group counts alone are insufficient if folds lack contrasts or classes.
- Decide pointwise versus pairwise learning only after the label structure is established. Pairwise XGBoost is a possible implementation option for a genuine, independent pair-comparison target; it is not the default scientific objective.

## 8. Next task

Recommended next task: **Task 10D.28 — Expression Analysis Contract and Population Gate Specification**. Have the scientific owner approve the definitions and reporting units for target abundance, same-cell co-expression/coverage, and matched tumor/reference contrasts; resolve source-specific population and provenance gaps for each intended indication; then implement only a read-only analytical result path with provenance and unavailable states. Do not fit a model as part of that task. Reopen supervised learning only after a separate endpoint/data feasibility decision documents comparable labels and independent evaluation groups.

## 9. Tests and validation

- Read and checked the current Task 10D.25 and 10D.26 conclusions and inspected current pairwise builder, XGBoost CLI, grouped split/evaluation, inference readiness gates, feature schema, expression calculation components, and React Model Evaluation page.
- Reviewed the primary GSE208113 study report and GEO accession reference. No dataset files were downloaded.
- `git diff --check`: **passed** after report creation.
- Automated tests: **not run**. This was a documentation-only scientific/architecture decision; no source code changed.
- No model training, fitting, predictions, rankings, evaluation metrics, or SHAP computations were run.
- No dataset, feature store, checkpoint, model artifact, database, application behavior, or existing working-tree change was modified. No commit or push was made.
