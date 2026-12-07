# Task 10D.112 — HNSCC Human Scientific Reviewer Handoff Package

**Dataset under review:** Head and Neck Squamous Cell Carcinoma (HNSCC) — GEO `GSE164690` (Kürten et al., *Nature Communications* 2021, DOI `10.1038/s41467-021-27619-4`)  
**Authoritative scientific status (preserved):** **`PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE MARKER SUPPORT ONLY — HUMAN REVIEW PENDING`**  
**Review status:** **`HUMAN SCIENTIFIC REVIEW PENDING`**  
**Document role:** External reviewer onboarding guide, authoritative reading sequence, neutral question summary (incorporating Task 10D.97 correction), limitation disclosures, and sharing checklist. **This handoff document is a coordination artifact only; it does not perform biological validation, adjudicate cluster identity, or substitute for qualified human review.**

---

## 1. Purpose, Review Separation, and Governance Rules

This handoff package prepares an independent qualified review of BSPAI's single-cell transcriptomic biological assessment for **HNSCC (`GSE164690`) only**.

- **Separate disease review requirement:** HNSCC must be evaluated **independently** from HCC (`GSE156625`), NSCLC (`GSE131907`), and PDAC (`GSE205013`). HNSCC's sorting design (`PBL` peripheral blood vs tumor-derived `CD45+` vs tumor-derived `CD45−`), canonical `2,000`-HVG exclusion of pan-T markers, gene-wise z-scored expression scale (`-5.6838` to `10.0`), and unresolved `134,606` vs `143,441` cell-count difference are specific to `GSE164690` and must **not** be conflated with HCC or NSCLC workflows.
- **Bounded scope of the decision:** The current classification (`PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only`) reflects an initial screening plausibility check on scaled `2,000`-HVG cluster summaries (`Task 10D.87`) paired with independent AI-assisted audit diagnostics (`Task 10D.109`). It does **not** certify the `27` computational Leiden clusters as a validated cell-type taxonomy, prove tumor malignancy, validate protein/functional activity, or authorize target ranking or pairwise model training (`BLOCKED` / `NO-GO`).
- **Independent judgment and acceptable non-assessment:** You are asked to assess the package neutrally without presupposed outcomes. For every item, selecting **`Cannot assess — insufficient evidence`** is explicitly valid whenever missing pan-T markers, unresolved barcode counts, scaled summary limits, or absent external reference matrices prevent a confident call.
- **Blank template safeguard:** Both the Task 10D.97-corrected questionnaire (`docs/task_10d_95_hnscc_human_review_questionnaire.md`) and reviewer response form (`docs/task_10d_95_hnscc_reviewer_response_template.md`) are **completely blank** (`0` preselected choices or pre-filled reviewer details).

---

## 2. Required Specialist Reviewer Expertise & Independence

Because HNSCC involves mucosal squamous pathology, three-compartment FACS sorting, immune-lineage dropouts in HVG space, and viral HPV biology (`6` HPV+ / `12` HPV− cases at study level), the reviewer (or complementary panel) must be independent of BSPAI, disclose conflicts of interest, and span:

| Expertise Domain | Specific Competencies Required for This HNSCC Review |
|---|---|
| **Head-and-Neck Pathology & HNSCC Tumor Biology** | Squamous epithelial differentiation (`KRT5/14/17/19/SFN`), mucosal basal vs malignant keratinocytes, HPV-related (`E1`/`E6`/`E7`) vs HPV-unrelated head-and-neck pathology, tumor-stroma (`CAF` vs normal fibroblast vs pericyte/vascular mural), and awareness that neither `CD45−` sorting nor keratin expression alone proves malignancy without CNV/genomics/pathology. |
| **Tumour Immunology & TME** | Immune compartments across peripheral blood (`PBL`) versus tumor-infiltrating leukocytes (`CD45+`), cytotoxic `CD8` T vs `NK` vs `CD4`/naive/central-memory vs `Treg`, plasma-cell `CD45` surface downregulation (`PTPRC`-dim plasma cells crossing `CD45+`/`CD45−` gates), and `pDC`/`cDC` heterogeneity. |
| **Single-Cell Transcriptomics & Computational Validation** | Consequences of unconstrained `2,000`-HVG filtering dropping constitutively expressed pan-T/`CD4`/`PECAM1`/`EPCAM` genes, mathematical limits of gene-wise z-scored `log1p` means (`max_value=10` clipping, negative means, zero exact zeros vs raw detection %), FACS carryover/doublet artifacts, mitochondrial/heat-shock stress clusters (`C10`, `C23`), and raw-to-QC barcode reconciliation (`151,680` -> `143,441` vs GEO `134,606`). |
| **Source Metadata & Cross-Study Provenance *(recommended)*** | Interpreting `51` GSM sorting libraries as repeated fractions across `18` `HN` case groups (`HN01–HN18`, missing `CD45−` in `HN02–HN04`), single-patient cluster dominance (`C13` `86.2%` `HN01`, `C14/17/18/19/21/22`), and participant non-overlap checks for candidate cohorts (`GSE103322`, `GSE172577`). |

---

## 3. Authoritative Package Manifest and Strict Reading Order

Review the HNSCC documents in the sequence below so baseline methodology, the independent package audit & Task 10D.97 wording correction, and deep Task 10D.109 diagnostics are integrated cleanly before completing the questionnaire and template.

### Tier 1 — Authoritative Package (Read in This Exact Order)

| Order | Document Path | Role in Review | Critical Scope / Provenance Note |
|---:|---|---|---|
| **1** | `docs/task_10d_112_hnscc_human_reviewer_handoff.md` | **This handoff guide** | Sets HNSCC boundaries, expertise requirements, reading order, limitations, and dispatch checklist. |
| **2** | `docs/task_10d_95_hnscc_human_review_readiness.md` | **Package readiness & cluster summary** | Summarizes clustering sidecar stability (`determinism ARI 1.000`, `seed ARI 0.770`, `subsample ARI 0.476`, `silhouette 0.183`, `AMI 0.331`), library counts (`18` PBL / `18` CD45+ / `15` CD45−), and package structure (`9,301` B). |
| **3** | `docs/task_10d_87_hnscc_initial_biological_validation_report.md`, `..._marker_panel_v1.md`, `..._validation_criteria_v1.md`, `..._metadata_completeness.md`, & `..._evidence_provenance_inventory.md` | **Authoritative baseline validation record (`Task 10D.87`)** | Documents the `143,441 × 2,000` canonical check, `73`-gene screening panel (`47` present / `26` absent), operational `27`-cluster rules (`6` Supported broad-lineage, `14` Partially supported, `4` Ambiguous, `3` Not assessable, `0` Unsupported), metadata gaps, and artifact SHA-256 hashes. |
| **4** | `docs/task_10d_96_hnscc_human_review_package_independent_audit.md` | **Independent audit & `Task 10D.97` correction context** | Verifies exact `1,971`-row (`73 × 27`) and `51`-library arithmetic (`PASS WITH MINOR CORRECTIONS`, `9,026` B); Section 8 identified non-neutral Item 5 wording (`"Confirm that..."`) subsequently corrected in **Task 10D.97**. |
| **5** | `docs/task_10d_109_hnscc_scientific_evidence_reassessment.md`, `..._claim_evidence_matrix.csv`, & `..._remaining_validation_gaps.md` | **AI-assisted scientific reassessment & gap register (`Task 10D.109`)** | Audits all `27` clusters (`CL-00`–`CL-26`) and `12` dataset claims (`DS-01`–`DS-12`), flags **`C13` (`86.2%` `HN01` skew)**, provides read-only raw-count diagnostics on `hnscc_leiden.h5ad` explaining HVG-masked `C00`/`C10`/`C23`/`C01`/`C03`/`C05`/`C07` (`71,951` cells), diagnoses `C10`/`C23`/`C26`/`C21` (`E1`/`E7` + `3.3%` `EPCAM`) and `CD45−` FACS bleed-through, and catalogs `GAP-HNSCC-01`–`11`. Strictly **not** human review. |
| **6** | `docs/task_10d_110_three_dataset_human_review_coordination_audit.md` *(Section 5 & Sections 6–13)* | **Cross-dataset governance & coordination audit** | Verifies HNSCC questionnaire neutrality post-`10D.97`, blank template status, separation from NSCLC/HCC, and readiness (`READY TO SHARE`, `46,005` B). *(Review HNSCC and governance sections only; do not generalize HCC/NSCLC findings to HNSCC.)* |
| **7** | `docs/task_10d_95_hnscc_human_review_questionnaire.md` *(Task 10D.97-corrected)* | **Structured assessment questions (`Items 1–11`)** | Neutral `11`-item questionnaire (`7,792` B); confirm Item 5 uses open `"How should the GEO..."` / `"Does that evidence support..."` wording rather than legacy `"Confirm that..."`. Remain blank until you respond. |
| **8** | `docs/task_10d_95_hnscc_reviewer_response_template.md` | **Official blank response form** | Structured form capturing reviewer metadata, COI, overall assessment, cluster comments, `5` methodological concern prompts, additional evidence needed, and final checkboxes (`3,217` B). |

### Tier 2 — Supporting Data Artifacts & Historical Audit Reports *(Optional Verification Context)*

- `docs/task_10d_23_hnscc_scientific_remediation_report.md` (`13,771` B) & `data/precomputed_features_hnscc.json` (`8,861` B) — documents why the `9`-row legacy HNSCC feature store (`raw` UMI counts, unvalidated Leiden IDs, no verified PBL exclusion, `safety_score: NaN`) remains **`BLOCKED`**.
- `data/hnscc_geo_fraction_manifest.csv` (`51` GSM -> `18` `HN` case -> `PBL`/`CD45+`/`CD45−` rows) and `data/processed/qc_hnscc_leiden.json` (`151,680 -> 143,441`, `8,239` QC-removed).
- Assessment & clustering CSVs (gitignored under `data/processed/experiments/`): `hnscc_cluster_assessment.csv` (`27` rows), `hnscc_marker_summary_v1.csv` (`1,971` rows), `hnscc_clusters_v1.csv.gz` (`143,441` rows), `hnscc_clustering_v1.json`.
- AnnData artifacts (optional read-only inspection): `data/processed/hnscc.h5ad` (`143,441 × 2,000` dense `float64` scaled HVGs) and full-gene integer count files `data/processed/hnscc_leiden.h5ad` (`143,441 × 33,545`) / `hnscc_raw.h5ad` (`151,680 × 33,545`).

### Explicit Disclosure of Absent Reference Data in Checkout

- **Zero independent HNSCC scRNA-seq reference matrices locally:** `GSE103322` (Puram et al., *Cell* 2017) and `GSE172577` (Peng et al., *Oral Oncol* 2021) exist locally solely as literature citations—neither cohort has been downloaded or quantitatively compared. No healthy/normal head-and-neck tissue atlas exists in `GSE164690` or anywhere in the repository. Author post-QC barcode whitelists matching GEO's `134,606` cell count are also absent locally.

---

## 4. Neutral Summary of Scientific Questions Under Review

`docs/task_10d_95_hnscc_human_review_questionnaire.md` (with Task 10D.97 Item 5 neutrality applied) asks **11 open-ended questions**. Each accepts **`Supported`**, **`Partially supported`**, **`Not supported`**, or **`Cannot assess — insufficient evidence`**, plus reasoning/citations, confidence (`Low` / `Moderate` / `High`), and follow-up. Note that Task 10D.109 also highlights `C13` (`86.2%` `HN01`) and full-gene raw count diagnostics for your independent consideration alongside Items 1–11:

| Item | Topic | Neutral Scientific Question Posed to the Reviewer |
|---:|---|---|
| **1** | **Broad-lineage interpretation** | Evaluate whether the `6` broad-lineage-supported and `14` partially supported calls are appropriately bounded to broad marker plausibility, or whether any should be downgraded/withheld (including weighing `C13`'s `86.2%` single-case `HN01` concentration documented in Task 10D.109). |
| **2** | **73-gene marker panel** | Assess the biological adequacy, gene-family coverage, specificity boundaries, and caveats of the `73`-gene panel for `GSE164690` broad-lineage screening. |
| **3** | **Missing pan-T & CD4 markers** | Assess how materially the omission of `CD3D`, `CD3E`, `TRAC`, `CD2`, `CD4`, `IL7R`, and `LTB` from canonical `2,000`-HVG `X` limits T-cell, CD4, Treg, and T/NK conclusions (`C00`, `C10`, `C23`, `C01`, `C03`, `C05`, `C07`), and specify evidence needed to resolve these lineages. |
| **4** | **Scaled signal summaries** | Evaluate whether cluster means/SDs of z-scored `log1p` signal suffice for a broad plausibility screen, confirm the implications of negative values and missing exact zeros for `%` detection claims, and identify required count/cell-level evidence. |
| **5** | **PBL & tumor fractions *(Task 10D.97-corrected)*** | Interpret the GEO and study-source evidence for `PBL`, tumor `CD45+`, and `CD45−` fractions neutrally: evaluate whether it supports describing `PBL` as blood and `CD45−` as tumor non-immune cells, define evidence required for healthy tissue or malignant epithelial claims, and assess fraction impacts on `C2`, `C4`, `C6`, `C13`, and `C15` (citing contrary evidence if applicable). |
| **6** | **`134,606` vs `143,441` vs `151,680` counts** | Evaluate how the unresolved `+8,835`-cell surplus over GEO's `134,606` cells (`151,680 -> 143,441` local QC of `8,239` cells) affects cluster confidence and what barcode manifests/QC provenance are needed to reconcile it. |
| **7** | **Case-group breadth & replication** | Judge whether `18` study-coded `HN` case labels across `51` libraries (with missing `CD45−` in `HN02–HN04` and no direct patient IDs in `obs`) support the stated claims, and identify claims needing case-level grouping or remaining unavailable. |
| **8** | **Cluster-level conclusions** | Evaluate whether specific clusters need downgrading or stronger caution—specifically PBL-enriched myeloid (`C2`, `C15`), epithelial `C13` (and single-case epithelial/plasma `C14`, `C17`–`C19`, `C21`–`C22`), and `CD45−`-conflicted `C4`/`C6`. |
| **9** | **Independent references (`GSE103322`, `GSE172577`)** | Assess suitability of `GSE103322` and `GSE172577` as future independent references and specify required annotation, tissue, gene-coverage, and participant non-overlap checks prior to any independent validation claim. |
| **10** | **Malignancy & normal-tissue claims** | Specify orthogonal evidence required before labeling any epithelial cluster malignant, and evaluate whether `GSE164690` lacks normal head-and-neck tissue and blocks tumor-vs-normal comparisons. |
| **11** | **Overall caution & priority next evidence** | Evaluate whether `PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only` is appropriately calibrated, define minimum analyses needed before revisiting the status, and specify claims that must remain withheld. |

---

## 5. Dataset-Specific Evidence Limitations & Prohibited Interpretations

### Verified Evidence Limitations

1. **Exclusion of `26 / 73` panel genes in canonical `2,000`-HVG matrix (`GAP-HNSCC-02`):** Unconstrained Seurat HVG selection (`dispersions_norm >= 0.9721`) dropped all `4` pan-T (`CD3D`, `CD3E`, `TRAC`, `CD2`), all `3` CD4 (`CD4`, `IL7R`, `LTB`), `CD8A`, `NKG7`, `IKZF2`, `CD37`, `SDC1`, `TYROBP`, `FCER1G`, `CD68`, `CLEC4C`, `CLEC9A`, `XCR1`, `PECAM1`, `CDH5`, `CSPG4`, `EPCAM`, `TP63`, `SOX10`, `MPZ`, and `MKI67`. Read-only `hnscc_leiden.h5ad` checks show all `26` exist with strong raw detection (`CD3D` `86.9%` in `C00`, `58.1%` in `C10`, `72.8%` in `C23`; `NKG7` `99.9%` vs `CD3D` `10.8%` in `C07`), demonstrating canonical `2,000`-HVG blind spots across `71,951` cells (`50.16%`).
2. **Gene-wise z-scored scaled signal limits (`hnscc.h5ad`):** Values span `−5.6838` to `10.0` with no exact zeros (`normalize_total(1e4)` -> `log1p` -> `2,000`-HVG -> `scale(max_value=10)`). Rare clusters saturate at the `10.0` clip (`C25` `n=325`: `TPSB2=9.99, sd=0.10`; `C26` `n=17`: `PF4/PPBP/TUBB1=10.00`), negative scaled means do not mean zero transcripts, and large SDs (`C16`: `LILRA4 sd=4.35`) mask intra-cluster admixture/doublets.
3. **PBL vs tumor sorting fractions & FACS bleed-through (`GAP-HNSCC-04`, `GAP-HNSCC-08`):** `PBL` (`37,782` cells) is peripheral blood (dominates `C02` `87.6%`, `C15` `86.5%`, `C07` `81.3%`, `C26` `76.5%`). `CD45−` (`42,457` cells; missing in `HN02–HN04`; `13.12%` QC attrition including `54.99%` loss in `HN15 CD45−`) mixes epithelium, endothelium, fibroblasts, pericytes, **and immune/plasma carryover** (`C04` `21.1% CD45−` with `74.8% MS4A1+`; `C00` `14.3% CD45−` with `82.4% CD3D+`; `C06` `15.1% CD45−` with `55.2% CD68+`; `C18`/`C19` `39.4%`/`42.8%` `CD45−` with `79.4%–84.2% MZB1+` & `14.1%–15.1% PTPRC+`).
4. **Unresolved `134,606` vs `143,441` cell-count difference (`GAP-HNSCC-05`):** Local `151,680 -> 143,441` (`−8,239` QC exclusions) is reconciled `51/51` against `GSE164690_RAW.tar`, **but `+8,835` extra cells vs GEO/Kürten et al. (`134,606`) remain unexplained** due to absent author post-QC barcode whitelists. Unretained stress (`C10` `4,504`, `med_counts=821.5`, `med_mt=9.22%`), heat-shock (`C23` `882`), platelet (`C26` `17`), or doublet cells (`C09` `4,526`, `C20` `1,087`) could influence proportions.
5. **Single-case dominance & unbalanced replication (`GAP-HNSCC-07`, `GAP-HNSCC-10`):** `51` libraries belong to `18` `HN` case groups (`HN01–HN18`). Unweighted case counting permitted **`C13` (`86.2%` `HN01`, `5` cases `>=50` cells)** into `Supported`, while `C14` (`99.5%` `HN13`), `C17` (`77.4%` `HN12`), `C18` (`69.3%` `HN17`), `C19` (`82.0%` `HN17`), `C21` (`99.9%` `HN16`, HPV `E1`/`E7` + `3.3%` raw `EPCAM`), and `C22` (`99.4%` `HN14`) reflect extreme case skew. `obs` lacks per-cell HPV, stage, outcome, or cross-cohort patient IDs.
6. **Zero independent local reference comparisons or normal tissue (`GAP-HNSCC-03`, `GAP-HNSCC-06`):** `GSE103322` and `GSE172577` have not been downloaded or analyzed; no normal head-and-neck tissue exists locally; zero CNV/WES/histology/protein assays exist; `data/precomputed_features_hnscc.json` is `BLOCKED`.

### Prohibited Interpretations (Explicitly Withheld by Governance)

- Do **not** represent the `27` Leiden clusters as a validated head-and-neck cell-type taxonomy or use `validated_computational` (`seed ARI 0.770`, `subsample ARI 0.476`) as biological proof.
- Do **not** equate `PBL` with healthy/normal head-and-neck tissue or use it for normal stroma/epithelial or `safety_score` baselines.
- Do **not** equate `CD45−` sorting, keratin expression (`KRT5/14/17/19/SFN`), or `HN16` `E1`/`E7` transcripts with malignant epithelium without CNV/genotype/pathology/author confirmation.
- Do **not** interpret gene-wise z-scored signal means (`>0` vs `<0`, clipping near `10.0`) as detection `%`, expression fold-change, or same-cell co-expression vs doublets/admixture.
- Do **not** resolve the `+8,835` GEO-vs-canonical cell-count discrepancy by assumption or extrapolate `51` libraries / `143,441` cells as independent patients (`18` `HN` cases).
- Do **not** cite `GSE103322` or `GSE172577` as completed validation comparisons, treat `C02`/`C15` (`>86%` PBL) as tumor macrophages, or generalize AI reassessment as human approval.

---

## 6. Practical Checklist for External Package Dispatch and Intake

### Pre-Dispatch Checks (Project Coordinator — Before Sending)

- [ ] Confirm package bundle is **HNSCC-only** (`Task 10D.87` suite, `Task 10D.95` readiness/questionnaire/template, `Task 10D.96` audit, `Task 10D.109` reassessment/matrix/gaps, `Task 10D.110` cross-check sections, and this `10D.112` handoff). Do **not** bundle HCC or NSCLC review questionnaires or findings.
- [ ] Verify SHA-256 hashes and confirm `docs/task_10d_95_hnscc_human_review_questionnaire.md` retains the **Task 10D.97 neutral Item 5 revision** (never send an un-corrected pre-`10D.97` draft).
- [ ] Verify `docs/task_10d_95_hnscc_human_review_questionnaire.md` and `docs/task_10d_95_hnscc_reviewer_response_template.md` have **zero checked checkboxes or pre-filled reviewer identity/date/opinion fields**.
- [ ] Attach a cover transmittal explicitly highlighting: *(a)* `26/73` panel genes (including all pan-T/`CD4`) were dropped from canonical `2,000`-HVG `X` (see `Task 10D.109 §4` read-only raw diagnostics); *(b)* `+8,835`-cell GEO vs local count gap (`134,606` vs `143,441`) is unresolved; *(c)* `C13`'s `86.2%` `HN01` dominance warrants scrutiny under Item 1/8; *(d)* zero independent reference matrices are staged locally; and *(e)* `"Cannot assess — insufficient evidence"` is valid on every item.
- [ ] Vet candidate HNSCC reviewers for domain coverage (head-and-neck pathology, tumour immunology, scRNA-seq scaling/HVG analysis) and independence / conflict-of-interest disclosure before sharing.

### Reviewer Return & Intake Verification (After Reviewer Submits)

- [ ] Check reviewer header fields (name, affiliation, expertise/qualifications, date, COI disclosure, confirmation — preserving any field intentionally omitted by the reviewer).
- [ ] Confirm the reviewer documented exact reviewed artifacts and noted missing items (e.g., full-gene log-normalized screening table, CNV calls, author `134,606` barcodes, `GSE103322`/`GSE172577` comparison data).
- [ ] Verify all `11` items (`Items 1–11`) contain explicit selections (`Supported` / `Partially supported` / `Not supported` / `Cannot assess — insufficient evidence`), reasoning, confidence, and follow-up, plus cluster-level notes and final recommendation.
- [ ] Archive the signed reviewer response read-only without rewriting or sanitizing disagreements; retain `PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE MARKER SUPPORT ONLY — HUMAN REVIEW PENDING` until formal project governance evaluates the response alongside remaining `GAP-HNSCC` actions.
