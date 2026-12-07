# Task 10D.126 — HNSCC Qualified Human Review Handoff (Addendum)

**Dataset under review:** Head and Neck Squamous Cell Carcinoma (HNSCC) — GEO `GSE164690` (Kürten et al., *Nature Communications* 2021, DOI `10.1038/s41467-021-27619-4`)  
**Preserved biological status (unchanged):** **`PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only`**  
**Preserved review status (unchanged):** **`HUMAN SCIENTIFIC REVIEW PENDING`**  
**Document role:** Focused handoff **addendum / cover note** for qualified human review. It adds Task 10D.121 `safety_score` and normal-reference evidence plus T/NK-specific adjudication prompts to the existing Task 10D.112 handoff and Task 10D.95 questionnaire/template.

> **No human review has been performed, simulated, or implied by this document.** No reviewer identity, decision, confidence rating, or recommendation is pre-filled anywhere in this document. All decision fields in §9 are blank.

---

## 1. Purpose, Scope, and Non-Duplication

This addendum does **not** replace the existing review package and does **not** repeat its full contents. It exists because Task 10D.121 produced new, decision-relevant evidence about `safety_score`, the absence of normal head-and-neck mucosa, and external normal-reference eligibility, and because the T/NK and unresolved-cluster questions warrant explicit specialist adjudication.

| Review need | Where it is already handled | What Task 10D.126 adds |
|---|---|---|
| Reviewer onboarding, reading order, dispatch checklist | `docs/task_10d_112_hnscc_human_reviewer_handoff.md` | A short companion cover note that points to the existing package and adds only the 10D.121/10D.126 delta |
| Structured 11-item biological questionnaire | `docs/task_10d_95_hnscc_human_review_questionnaire.md` | Focused T/NK, unresolved-cluster, case-concentration, and safety-score adjudication prompts in §7 |
| Blank reviewer response form | `docs/task_10d_95_hnscc_reviewer_response_template.md` | A complementary blank decision form limited to the addendum questions in §9 |
| Independent package audit | `docs/task_10d_96_hnscc_human_review_package_independent_audit.md` | No re-audit; source references only |
| Detailed cluster diagnostics and gap register | `docs/task_10d_109_hnscc_scientific_evidence_reassessment.md`, `..._remaining_validation_gaps.md` | A condensed evidence snapshot and adjudication framing, not a restatement |
| `safety_score` and normal-reference assessment | `docs/task_10d_121_hnscc_safety_score_normal_reference_assessment.md`, `..._evidence_matrix.csv`, `..._audit.json` | The reviewer-facing summary and decision questions derived from that evidence |

**Boundary statement:** This addendum is a coordination and review-preparation artifact. It does not adjudicate cluster identity, validate malignancy, approve a normal reference, compute or impute `safety_score`, or change any biological classification, label, endpoint, feature, or training-readiness state.

---

## 2. Preserved Status, Prohibitions, and Change Control

### 2.1 Status That Must Not Change in This Handoff

- **Biological classification:** `6` Supported — broad lineage only / `14` Partially supported / `4` Ambiguous / `3` Not assessable / `0` Unsupported, across `27` Leiden clusters (`0`–`26`).
- **Human review:** `HUMAN SCIENTIFIC REVIEW PENDING`.
- **Training and labels:** blocked; `0` accepted pairwise labels; scientific endpoint registry `NONE_APPROVED`; HNSCC feature store `0/9` complete.
- **`safety_score`:** `NaN` in `9/9` HNSCC rows; `normal_split = "unavailable"`.

### 2.2 Prohibitions for Reviewers and Coordinators

1. **Do not substitute PBL for normal tissue.** PBL is peripheral blood, not healthy head-and-neck mucosa, epithelium, or stroma. It is scientifically invalid and programmatically rejected by `feature_engineering/provenance.py`.
2. **Do not impute, constrain, or otherwise manufacture `safety_score`.** A value of `0.0` is not neutral; it encodes a zero tumor-versus-normal delta and is explicitly forbidden under the current feature contract.
3. **Do not treat `CD45+` or `CD45−` sorting as a normal reference.** Both are tumor-site fractions; `CD45−` contains malignant and non-malignant cells plus documented immune/plasma carryover.
4. **Do not reclassify clusters in this handoff.** Raw-count diagnostics explain why canonical calls were made; they do not override canonical v1 classifications without a versioned full-gene normalized assessment and qualified human review.
5. **Do not change training readiness, endpoints, labels, or features.** The handoff is review preparation only.
6. **Do not describe AI-assisted audits as human review.** Task 10D.109 and Task 10D.121 are AI-assisted, read-only analyses.

### 2.3 Acceptable Reviewer Positions

For every addendum question, all of the following are valid: **Supported**, **Partially supported**, **Not supported**, and **Cannot assess — insufficient evidence**. A reviewer may also decline to answer or identify a question as outside their expertise; the project must preserve that response without sanitizing it.

---

## 3. Existing Broad-Lineage Marker Evidence (Referenced, Not Re-Derived)

The following is a snapshot of the existing Task 10D.87 classification and its Task 10D.109 reassessment posture. It is provided so reviewers can orient themselves before reading the primary evidence; it is not a new analysis.

| Task 10D.87 category | Clusters | Count | Cells (`%` of `143,441`) | Existing interpretation boundary |
|---|---|---:|---:|---|
| Supported — broad lineage only | `2, 8, 11, 13, 15, 25` | `6` | `29,654` (`20.67%`) | Broad marker plausibility only; no validated cell-type taxonomy, no malignancy proof |
| Partially supported | `1, 3, 4, 5, 6, 7, 12, 14, 17, 18, 19, 21, 22, 24` | `14` | `75,133` (`52.38%`) | Coherent but incomplete or fraction-confounded signals |
| Ambiguous | `0, 9, 16, 20` | `4` | `33,251` (`23.18%`) | Mixed, masked, or non-deconvolved signals |
| Not assessable | `10, 23, 26` | `3` | `5,403` (`3.77%`) | QC/stress, heat-shock, or tiny platelet cluster |
| Unsupported | None | `0` | `0` (`0.00%`) | No cluster was classified unsupported |
| **Total** | `0`–`26` | **`27`** | **`143,441`** | Exact reconciliation |

### 3.1 Broad-Lineage Signals Already Documented

- **Blood myeloid / monocyte-like:** `C02` (Supported) and `C15` (Supported) are dominated by PBL (`87.6%` and `86.5%`). They are blood-derived myeloid signals, **not** tumor-associated macrophages.
- **Vascular / endothelial:** `C08` (Supported) and `C12` (Partially supported) show vascular signals (e.g., `CLDN5`, `VWF`, `MCAM`; raw `PECAM1`/`CDH5`).
- **Stromal / fibroblast / mural:** `C11` (Supported) and `C24` (Partially supported) show fibroblast/ECM or pericyte/mural signals. Normal fibroblast versus CAF cannot be resolved without a normal reference.
- **Epithelial:** `C13` (Supported), `C14`, `C17`, `C21`, `C22` (Partially supported) show keratin/`SFN`/`EPCAM` signals. Epithelial lineage does not establish malignancy.
- **Mast cell:** `C25` (Supported) shows `TPSB2`/`TPSAB1`/`KIT`/`FCER1A`; small cluster (`n=325`) with scaling saturation.
- **B / plasma cell:** `C04` (Partially supported) shows B-cell signals; `C18`/`C19` (Partially supported) show plasma-cell signals with CD45 downregulation and FACS carryover.

### 3.2 Caveats That Remain in Force

- **`C13` case concentration:** `86.2%` (`3,113/3,613`) of `C13` comes from `HN01`. It remains `Supported — broad lineage only` in canonical v1, but Task 10D.109 explicitly flags it for human review and possible downgrade.
- **Single-case epithelial clusters:** `C14` (`99.5%` `HN13`), `C17` (`77.4%` `HN12`), `C21` (`99.9%` `HN16`), and `C22` (`99.4%` `HN14`) are heavily case-skewed. `C21` uniquely shows HPV `E1`/`E7` with only `3.3%` raw `EPCAM`.
- **Scaled summaries are not detection:** canonical `hnscc.h5ad` is gene-wise z-scored (`−5.6838` to `10.0`), with no exact zeros. Cluster means/SDs cannot be read as percent positive, fold-change, or same-cell co-expression.
- **No independent biological validation** is claimed; `GSE103322`, `GSE172577`, and `GSE181919` are not locally compared.

**Primary sources for this section:** Task 10D.87 validation report and cluster assessment; Task 10D.95 readiness §3; Task 10D.109 reassessment §3; Task 10D.112 §4–§5. Reviewers should use those documents, not this snapshot, for detailed cluster-level evidence.

---

## 4. T/NK Ambiguity and Unresolved Clusters

### 4.1 Why T/NK Resolution Is Materially Limited

The canonical `2,000`-HVG matrix retained `47` of `73` panel genes and dropped `26`, including:

- **All four pan-T markers:** `CD3D`, `CD3E`, `TRAC`, `CD2`.
- **All three CD4 candidates:** `CD4`, `IL7R`, `LTB`.
- **Other lineage/state genes:** `CD8A`, `NKG7`, `IKZF2`, `CD37`, `SDC1`, `TYROBP`, `FCER1G`, `CD68`, `CLEC4C`, `CLEC9A`, `XCR1`, `PECAM1`, `CDH5`, `CSPG4`, `EPCAM`, `TP63`, `SOX10`, `MPZ`, and `MKI67`.

Task 10D.109 read-only diagnostics on `hnscc_leiden.h5ad` (`143,441 × 33,545` integer counts) show these genes are present in the full-gene matrix and often strongly detected in the very clusters where canonical HVG screening was blind. The affected region is large:

- **`29,889` cells (`20.84%`)** in `C00`, `C10`, and `C23` lost all T-cell core and CD4 markers, producing false-negative canonical summaries.
- **`42,062` cells (`29.32%`)** in T/NK-resolution clusters could not be separated into CD8 T-like, NK-like, CD4, or Treg-like states.
- Across `C00`, `C01`, `C03`, `C05`, `C07`, `C10`, and `C23` (`71,951` cells = `50.16%` of the dataset), HVG exclusion directly blocked T-lineage or T-versus-NK assessment.

### 4.2 Cluster-Level T/NK and Immune-Ambiguity Evidence

Raw detection percentages below are **read-only diagnostics from unnormalized full-gene counts**. They are not normalized expression estimates and do not alter canonical classifications.

| Cluster | Cells | Canonical class | Raw diagnostic signal (selected) | Existing interpretation and unresolved question |
|---|---:|---|---|---|
| `C00` | `24,503` | Ambiguous | `CD3D 86.9%`, `TRAC 86.4%`, `LTB 87.0%`, `CD3E 78.0%`, `IL7R 65.2%`, `CD2 61.0%`; `CD8A 7.6%`, `NKG7 11.2%` | Masked CD3+/CD4+/LTB+ T-lymphoid signal; canonical `Ambiguous` because all `47` retained markers were `<= -0.05`. Whether raw evidence justifies a different canonical posture is a review question. |
| `C01` | `15,261` | Partially supported | `CD3D 82.7%`, `TRAC 77.0%`, `CD2 66.2%`, `CD8A 53.5%`, `NKG7 86.7%`; `CD4 3.9%` | Coherent CD8 cytotoxic T-like pattern; T-versus-NK and `30.2%` PBL fraction mixing remain unresolved in v1. |
| `C03` | `12,442` | Partially supported | `CD3D 83.0%`, `TRAC 84.4%`, `CD2 85.6%`, `CD8A 60.2%`, `NKG7 88.4%`, `MKI67 12.0%` | Tumor-CD45+-enriched activated/exhausted/cycling CD8 T-like signature; definitive identity blocked by missing pan-T/`CD8A`/`NKG7` in v1. |
| `C05` | `8,549` | Partially supported | `CD3D 92.8%`, `TRAC 93.5%`, `CD2 87.8%`, `LTB 80.2%`, `IL7R 38.2%`, `CD4 31.7%` | Treg-like module (`FOXP3`, `IL2RA`, `CTLA4` present); missing pan-T/`CD4`/`IKZF2` keeps definitive Treg identity unconfirmed. |
| `C07` | `5,810` | Partially supported | `NKG7 99.9%`, `CD2 33.1%`, `CD3E 26.2%`, `TRAC 13.2%`, `CD3D 10.8%` | Predominantly NK-like PBL (`81.3%` PBL); minor CD3/NK-T overlap remains open. |
| `C10` | `4,504` | Not assessable | `CD3D 58.1%`, `TRAC 59.1%`, `LTB 48.5%`, `CD2 45.0%`, `IL7R 36.5%`, `PTPRC 59.5%` | Low-UMI (`med_counts=821.5`) / high-MT (`9.22%`, p95 `17.72%`) stressed lymphoid cluster. Whether it is a biological T subset or a QC/stress artifact is unresolved. |
| `C23` | `882` | Not assessable | `CD3D 72.8%`, `TRAC 71.2%`, `CD3E 59.0%`, `LTB 58.4%`, `CD2 51.4%`, `IL7R 41.6%`, `PTPRC 62.4%` | Heat-shock/stress T-lymphocyte signal (`HSPA1A/B`, `DNAJB1`); unassessable in canonical v1. |
| `C16` | `3,135` | Ambiguous | `LTB 54.6%`, `CD68 49.9%`, `CD4 44.9%`, `NKG7 28.2%`, `CD3D 21.5%` | Mixed pDC (`LILRA4`, `PLD4`, `PTCRA`, `JCHAIN`, `MZB1`) and cDC2/myeloid (`FCER1A`, `CLEC10A`, `CD1C`, `LYZ`, `CD68`) modules with high SDs. cDC versus pDC heterogeneity is unresolved. |
| `C09` | `4,526` | Ambiguous | `EPCAM 47.9%`, `CD68 28.0%`, `MKI67 13.7%` | Keratin plus `S100A8/A9` across mixed `CD45+`/`CD45−` fractions; `73.8%` `HN17`; high counts (`med_counts=9,732`) and doublet risk unassessed. |
| `C20` | `1,087` | Ambiguous | `EPCAM 51.9%`, `CD68 16.7%`, `MKI67 1.6%` | Almost entirely `CD45−` (`99.2%`), dominated by `HN16` + `HN08`; keratin/`S100A8/A9` co-elevation could be stress-epithelial expression, admixture, or doublets. |
| `C26` | `17` | Not assessable | `PF4`/`PPBP`/`TUBB1 = 10.00`; `CD3D 0%`, `PTPRC 0%`, `EPCAM 0%` | Tiny platelet/megakaryocyte-associated cluster, largely PBL (`13/17`); legitimately not assessable. |

### 4.3 Unresolved Clusters Requiring Adjudication

- **Ambiguous (`C00`, `C09`, `C16`, `C20`):** each has a plausible lineage signal but cannot be resolved from canonical mean/SD summaries alone. `C00` is the largest single unresolved opportunity: raw counts strongly suggest a masked T/CD4 population, but the canonical class remains `Ambiguous`.
- **Not assessable (`C10`, `C23`, `C26`):** QC/stress, heat-shock, and platelet signals respectively. Reviewers should decide whether they carry any biological interpretation or should be excluded from lineage claims.
- **Partially supported T/NK clusters (`C01`, `C03`, `C05`, `C07`):** broad identities are plausible, but the canonical evidence cannot prove CD8-versus-NK, CD4-versus-Treg, or fraction-of-origin claims.

### 4.4 What This Section Does Not Do

It does not reclassify `C00`, upgrade `C10`/`C23`, downgrade `C05`, or assign NK/T identity to `C07`. It identifies where specialist adjudication is required and what evidence would be needed to move beyond the existing broad-lineage posture.

**Primary sources:** Task 10D.109 §3–§4 and master cluster table; Task 10D.121 §4; Task 10D.112 §4–§5.

---

## 5. Patient- and Sample-Level Limitations

### 5.1 Library, Fraction, and Case Structure

| Fraction | GEO libraries | HN cases covered | Local canonical cells | Boundary |
|---|---:|---|---:|---|
| `PBL` | `18` | `18` | `37,782` | Peripheral blood; **not** normal head-and-neck tissue |
| `CD45+` | `18` | `18` | `63,202` | Tumor-site sorted immune fraction; not a fine cell-type label |
| `CD45−` | `15` | `15` (missing `HN02`–`HN04`) | `42,457` | Tumor-site non-immune fraction; not synonymous with malignant epithelium or normal tissue |
| Normal head-and-neck mucosa | `0` | `0` | `0` | **No local normal mucosal reference exists** |
| **Total** | **`51`** | **`18` case groups** | **`143,441`** | `51` libraries are **not** `51` independent patients |

### 5.2 Case Concentration and Replication Limits

| Cluster | Cells | Top case (% of cluster) | Cases total / with `>=50` cells | Implication |
|---|---:|---|---:|---|
| `C13` | `3,613` | `HN01` (`86.2%`) | `16 / 5` | Canonical `Supported` but explicitly flagged for review; possible downgrade |
| `C14` | `3,541` | `HN13` (`99.5%`) | `5 / 1` | Effectively single-case epithelial cluster |
| `C17` | `2,464` | `HN12` (`77.4%`) | `11 / 2` | Case-skewed epithelial signal |
| `C18` | `1,894` | `HN17` (`69.3%`) | `17 / 5` | Case-skewed plasma-cell signal |
| `C19` | `1,397` | `HN17` (`82.0%`) | `18 / 2` | Case-skewed plasma-cell signal |
| `C21` | `1,066` | `HN16` (`99.9%`) | `2 / 1` | Single-case HPV `E1`/`E7` cluster with low `EPCAM` |
| `C22` | `953` | `HN14` (`99.4%`) | `4 / 1` | Single-case epithelial cluster |
| `C09` | `4,526` | `HN17` (`73.8%`) | `12 / 4` | Ambiguous keratin/`S100A8/A9` cluster with case skew |

**Reviewer implication:** Broad-lineage support across a cluster does not establish recurrence across patients. Claims that a population is a general HNSCC feature require case-level recurrence and, ideally, an independent cohort.

### 5.3 Cell-Count and QC Discrepancy

| Quantity | Value | Status |
|---|---:|---|
| GEO / Kürten et al. reported cells | `134,606` | External publication count |
| Local raw cells (`hnscc_raw.h5ad`) | `151,680` | Reconciled `51/51` libraries against `GSE164690_RAW.tar` |
| Local canonical cells (`hnscc.h5ad`) | `143,441` | After BSPAI QC |
| BSPAI QC-removed cells | `8,239` (`5.43%`) | Recorded per library in `qc_hnscc_leiden.json` |
| Canonical minus GEO | **`+8,835`** | **Unresolved**; no author post-QC barcode whitelist locally |
| Raw minus GEO | `+17,074` | Unresolved at raw level |

The `+8,835` surplus cannot be assumed harmless. Publication-level QC could exclude low-UMI/high-MT cells (`C10` alone is `4,504` cells), heat-shock cells (`C23`, `882`), doublet-suspected cells (`C09`, `C20`), and platelets (`C26`). Cluster proportions and downstream feature counts are therefore contingent on unverified QC inclusion bounds.

### 5.4 Metadata, Patient Identity, and FACS Confounding

- `hnscc.h5ad` `obs` contains only `sample` and `leiden`; there is no per-cell `patient_id`, fraction, HPV status, stage, treatment, author cell type, or outcome field.
- `HN01`–`HN18` are study-coded case groups, not globally linkable patient identifiers. The cohort-level `6` HPV+ / `12` HPV− split is not attached to individual cells.
- `CD45−` libraries are missing for `HN02`–`HN04`; `CD45−` QC attrition is `13.12%`, including `54.99%` loss in `HN15 CD45−` and `29.53%` in `HN14 CD45−`.
- FACS gates are not clean: `C00` has `14.3%` of cells from `CD45−` libraries with `82.4%` `CD3D` detection; `C04` has `21.1%` `CD45−` cells with `74.8%` `MS4A1`; `C06` has `15.1%` `CD45−` cells with `55.2%` `CD68`; `C18`/`C19` have `39.4%`/`42.8%` `CD45−` cells with strong `MZB1` and low `PTPRC`, consistent with plasma-cell CD45 downregulation.
- No CNV, WES, histology, protein, or functional assay is locally staged. Malignancy cannot be assigned from keratin expression or `CD45−` sorting alone.

**Primary sources:** Task 10D.109 §5–§6; Task 10D.121 §4; Task 10D.95 readiness §5–§7; `data/hnscc_geo_fraction_manifest.csv`; `data/processed/qc_hnscc_leiden.json`.

---

## 6. Missing Normal-Mucosa Reference and `safety_score` Limitations

### 6.1 Local Normal-Reference Audit

| Candidate | Local availability | Eligible as HNSCC normal reference? | Reason |
|---|---|---|---|
| `PBL` (`37,782` cells) | Yes | **No — forbidden** | Peripheral blood is not mucosal/epithelial/stromal tissue; rejected by `validate_normal_reference_configuration` |
| Tumor `CD45+` (`63,202` cells) | Yes | **No** | Tumor-infiltrating immune fraction |
| Tumor `CD45−` (`42,457` cells) | Yes | **No** | Mixed tumor microenvironment with immune/plasma carryover and no malignancy classification |
| Normal head-and-neck mucosa | **No — `0` libraries** | **None available** | `GSE164690` profiled only tumor `CD45+`, tumor `CD45−`, and matched `PBL` |

### 6.2 Why PBL Cannot Be Substituted

The rejection is biological, empirical, and programmatic:

- **Biological:** circulating leukocytes are orthogonal to stratified squamous mucosa, salivary/oropharyngeal tissue, fibroblasts, and vascular beds.
- **Empirical:** PBL is silent for epithelial targets that normal mucosa expresses. For example, `EGFR` detection is `0.00%` in PBL versus `12.92%` in `CD45−`; `LGR5` is `0.00%` versus `1.39%`; `ERBB2` is `1.39%` versus `10.84%`. Using PBL as `expr_normal` would falsely inflate tumor enrichment and erase epithelial safety risk.
- **Programmatic:** `feature_engineering/provenance.py` raises `ValueError` whenever `PBL`, `peripheral blood`, or `blood` is supplied as a normal comparator.

### 6.3 HNSCC `safety_score` Store State

| Check | Result |
|---|---|
| HNSCC feature rows | `9` |
| Rows with finite `safety_score` | `0` |
| Rows with `safety_score = NaN` | `9/9` (`100%`) |
| Rows declaring `normal_split = "unavailable"` | `9/9` |
| Complete rows under the 11-feature contract | `0/9` |
| Rows containing PBL cells | `8/9` (only `ERBB2__ERBB3` has `0`) |
| Expression scale in store provenance | Raw integer UMI counts from `hnscc_leiden.h5ad`, not `log1p(CP10k)` |
| Population labels | Unvalidated Leiden IDs (`review_required`) |
| PBL exclusion filter recorded | No (`filter_applied: false` in legacy rows) |
| Training-ready? | **No** |

**Required reviewer position:** `safety_score` must remain `NaN` and unusable. It must not be set to `0.0`, bounded, averaged, copied from another indication, or computed from PBL, `CD45+`, `CD45−`, or internal cluster contrasts.

### 6.4 External Normal-Reference Candidates

| Accession | Normal mucosa? | Status | Reviewer-relevant limitation |
|---|---|---|---|
| `GSE103322` (Puram et al., *Cell* 2017) | No dedicated paired/healthy normal biopsies | **Unsuitable** | Smart-seq2 platform/scale mismatch; oral cavity only; no drop-in normal comparator |
| `GSE172577` (Peng et al., *Oral Oncol* 2021) | No; tumor-only | **Unsuitable** | `6` primary OSCC biopsies; cannot supply `expr_normal` |
| `GSE181919` (Choi et al., *Nat Commun* 2023) | Yes; `9` surrounding normal (`NL`) specimens | **Conditional candidate only** | Not acquired locally; unpaired to `GSE164690`; requires SHA-256 verification, `log1p(CP10k)` harmonization, anatomical subsite/HPV stratification, batch sensitivity analysis, and scientific/feature-owner approval |

`GSE181919` is **not** an approved normal reference and must not be described as one. It is the structurally closest public candidate for future work, not an available input.

### 6.5 What Would Be Required to Unblock `safety_score`

The Task 10D.121 roadmap requires, at minimum:

1. A formal feature-owner/scientific-owner decision between an approved external normal-mucosa comparator and a versioned `feature-schema/2.0` redesign.
2. Verified local acquisition of approved normal tissue with subsite/HPV metadata and SHA-256 checksums.
3. `log1p(CP10k)` normalization parity and batch/subsite sensitivity controls demonstrating that cross-study effects do not flip the sign of tumor-versus-normal deltas.
4. A full HNSCC v2 feature-store rebuild: full-gene preprocessing, explicit PBL exclusion, validated annotations, and patient/case-level aggregation.
5. Completed qualified human review, approved clinical endpoints, and curated pairwise labels.

**Primary sources:** Task 10D.121 §2–§8; `docs/task_10d_121_hnscc_safety_score_evidence_matrix.csv`; `docs/task_10d_121_hnscc_safety_score_audit.json`; Task 10D.112 §5; `feature_engineering/provenance.py`.

---

## 7. Questions Requiring Specialist Adjudication

These questions **supplement** the 11-item Task 10D.95 questionnaire; they do not replace it. Reviewers should answer the full questionnaire and use the following to focus T/NK and safety-score adjudication. Every question accepts **Supported / Partially supported / Not supported / Cannot assess — insufficient evidence**, plus rationale, confidence, and follow-up.

| ID | Adjudication question | Evidence to weigh | Related 10D.95 item |
|---|---|---|---|
| **Q-S1** | Given the loss of all pan-T markers, `CD8A`, and `NKG7` from the canonical matrix, are the `C01`/`C03` CD8 T-like and `C07` NK-like interpretations adequately supported as broad-lineage calls, or should any be withheld? | `C01`/`C03` raw `CD3D`/`TRAC`/`CD8A`; `C07` `NKG7 99.9%` with `CD3D 10.8%`; PBL fractions | Item 3 |
| **Q-S2** | Should `C00` remain `Ambiguous`, or does the read-only `CD3D`/`TRAC`/`LTB`/`CD3E`/`IL7R`/`CD2` evidence justify a different canonical posture after a versioned full-gene normalized re-score? | `C00` raw detection; all `47` retained markers `<= -0.05`; `14.3%` `CD45−` carryover | Items 1, 3, 8 |
| **Q-S3** | Is `C05` sufficiently supported as Treg-like given `FOXP3`/`IL2RA`/`CTLA4` in the HVG matrix but missing `CD4`, `IL7R`, `LTB`, and `IKZF2`? | `C05` raw `CD3D 92.8%`, `CD4 31.7%`; canonical Treg module | Item 3 |
| **Q-S4** | Are `C10` and `C23` biological T-cell states, QC/stress artifacts, or both, and should they be excluded from T/NK lineage claims? | `C10` low UMI/high MT; `C23` heat-shock genes; both retain pan-T RNA in raw counts | Items 6, 8 |
| **Q-S5** | Does `C16` represent pDC, cDC2, a mixture, or doublets/admixture, and what cell-level evidence is required to resolve it? | `LILRA4`/`PLD4`/`PTCRA` vs `FCER1A`/`CLEC10A`/`CD1C`; high SDs; mixed fractions | Item 8 |
| **Q-S6** | Do the case-concentration patterns (e.g., `C13` `86.2%` `HN01`; `C14` `99.5%` `HN13`; `C21` `99.9%` `HN16`) undermine broad-lineage claims, and should any cluster be downgraded or withheld? | Master case-concentration table; `5`-case threshold; single-case epithelial clusters | Items 1, 7, 8 |
| **Q-S7** | Do the FACS carryover and CD45-downregulation patterns in `C00`, `C04`, `C06`, `C18`, and `C19` change the interpretation of those clusters, particularly the partial calls for `C04`/`C06`/`C18`/`C19`? | Cross-fraction contamination percentages and marker detection | Items 5, 8 |
| **Q-S8** | Does the unresolved `134,606` vs `143,441` vs `151,680` cell-count discrepancy materially affect confidence in cluster proportions, and which claims should remain provisional until barcode-level reconciliation? | `+8,835` surplus; QC-removed `8,239`; stress/doublet/platelet clusters | Item 6 |
| **Q-S9** | Is PBL categorically invalid as a normal reference, and is `GSE181919` `NL` conditionally acceptable only after acquisition, harmonization, subsite/HPV matching, and owner approval? | Task 10D.121 §4–§5; empirical PBL distortion; provenance guard | Item 10 |
| **Q-S10** | Is `NaN` the only defensible current `safety_score`, and what minimum evidence and governance approvals are required before any finite HNSCC value can be used? | `9/9` NaN; `normal_split unavailable`; forbidden imputation and internal-contrast options | Items 10, 11 |

**Facilitation note:** If a reviewer believes a question is outside their expertise, they should say so and, where possible, identify the specialist needed. The project should not pressure a reviewer toward a particular answer and should preserve dissenting or non-assessment responses verbatim.

---

## 8. Reviewer Qualifications and Conflict-of-Interest Requirements

### 8.1 Required Expertise

A single reviewer may cover multiple domains, but the review panel collectively must cover all of the following. A reviewer who does not cover a domain should not be asked to adjudicate questions that depend on it.

| Domain | Minimum competency for this HNSCC addendum |
|---|---|
| **Head-and-neck pathology / HNSCC tumor biology** | Squamous differentiation, mucosal basal versus malignant keratinocytes, HPV-related versus HPV-unrelated disease, tumor–stroma distinctions, and the limits of keratin/`EPCAM` expression as malignancy evidence |
| **Tumor immunology / T/NK/Treg/DC biology** | CD8 cytotoxic T versus NK versus CD4/naive/memory versus Treg; `FOXP3`/`IL2RA`/`CTLA4` interpretation; pDC versus cDC2 heterogeneity; FACS carryover and CD45 downregulation |
| **Single-cell transcriptomics / computational methods** | Consequences of unconstrained `2,000`-HVG selection; `normalize_total`/`log1p`/`scale(max_value=10)`; z-scored means versus detection; doublet and stress signatures; raw-to-QC barcode reconciliation |
| **Normal-reference and `safety_score` methodology** | Tumor-versus-normal delta logic; why blood is not tissue; cross-study harmonization; subsite/HPV confounding; feature-contract constraints |
| **Patient-level biostatistics / provenance** | Case-level aggregation, repeated fractions, missing libraries, single-case dominance, and non-independence of `51` libraries across `18` cases |
| **HNSCC clinical/metadata context *(recommended)*** | HPV status, anatomical subsite, treatment naivety, and outcome interpretation |

### 8.2 Independence

Reviewers must be independent of BSPAI and of the original `GSE164690` study team for the specific judgments requested. At minimum, a reviewer must **not**:

- Be an employee, contractor, officer, or current collaborator of BSPAI.
- Be an author or close collaborator of Kürten et al. (2021) or of the cited reference studies, where that relationship could bias adjudication.
- Have contributed to the Task 10D.87 classifications, Task 10D.109 reassessment, or Task 10D.121 `safety_score` assessment under review.
- Have a financial, commercial, competitive, or publication interest that could be affected by the review outcome.

### 8.3 Conflict-of-Interest Disclosure

Each reviewer must provide a written disclosure covering:

- Employment, consulting, advisory, or equity relationships with BSPAI or relevant commercial entities.
- Authorship, collaboration, or grant relationships with the `GSE164690` investigators or cited reference authors.
- Prior involvement in HNSCC single-cell studies, normal-mucosa references, or `safety_score` methods that could create a competing interest.
- Institutional, familial, or personal relationships that a reasonable reader would consider relevant.
- Any inability to review a specific cluster, dataset, or question impartially.

A disclosed conflict does not automatically disqualify a reviewer, but the project must document the conflict and decide whether mitigation (e.g., co-review, exclusion from a specific question) is required. Undisclosed conflicts are a governance failure.

### 8.4 Confidentiality and Data Handling

- Reviewers must treat unreleased data, documents, and internal diagnostics as confidential.
- Reviewers must not redistribute controlled-access data or attempt re-identification of study participants.
- Reviewers must follow the data-use terms of `GSE164690` and any external reference dataset.
- Reviewer responses should be returned through the project's designated channel and archived read-only.

### 8.5 Panel Composition and Sign-Off

- A single reviewer with all required expertise is acceptable; otherwise, a panel with clearly assigned domains is required.
- Each reviewer signs their own decision form and COI statement.
- The project must record which reviewer adjudicated which question.
- A panel chair may summarize consensus, but must preserve individual dissents and non-assessments.

---

## 9. Blank Reviewer Decision Form (Addendum)

> **Status:** Blank form. No reviewer identity, response, confidence rating, checkbox, or recommendation has been pre-filled. Complete only if you are an actual qualified reviewer. This form supplements, and does not replace, `docs/task_10d_95_hnscc_reviewer_response_template.md`.

### 9.1 Reviewer Information

- Reviewer name: ________________________________________________
- Degree(s) / credentials: ________________________________________________
- Institutional affiliation: ________________________________________________
- Department / role: ________________________________________________
- Relevant expertise and qualifications: ________________________________________________
- Review date (`YYYY-MM-DD`): ________________________________________________
- Documents and artifacts actually reviewed: ________________________________________________
- Materials unavailable or not inspected: ________________________________________________
- Conflicts of interest or relevant relationships: ________________________________________________

### 9.2 Scope and Limitations of This Review

- Scope actually reviewed: ________________________________________________
- Addendum questions answered: ________________________________________________
- Addendum questions declined or deemed outside expertise: ________________________________________________
- Review limitations: ________________________________________________

### 9.3 Addendum-Specific Decisions

For each question, select one: **Supported / Partially supported / Not supported / Cannot assess — insufficient evidence**. Add rationale, confidence (`Low` / `Moderate` / `High`), and follow-up.

| ID | Decision (blank) | Rationale | Confidence | Recommended follow-up |
|---|---|---|---|---|
| **Q-S1** T/NK resolution (`C01`/`C03`/`C07`) | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S2** `C00` masked T/CD4 posture | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S3** `C05` Treg-like support | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S4** `C10`/`C23` stress versus biology | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S5** `C16` pDC/cDC/mixture | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S6** Case concentration and downgrade | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S7** FACS carryover in `C00`/`C04`/`C06`/`C18`/`C19` | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S8** Cell-count discrepancy impact | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S9** PBL invalidity and `GSE181919` conditionality | ____________________ | ____________________ | __________ | ____________________ |
| **Q-S10** `safety_score` must remain `NaN` | ____________________ | ____________________ | __________ | ____________________ |

### 9.4 `safety_score` and Normal-Reference Determination

- Is `safety_score` currently computable from existing evidence? Yes / No / Cannot assess — insufficient evidence: ____________________
- Is PBL acceptable as a normal reference? Yes / No / Cannot assess — insufficient evidence: ____________________
- Is any external normal-mucosa dataset approved for use today? Yes / No / Cannot assess — insufficient evidence: ____________________
- If no, what is the minimum evidence required before approval? ________________________________________________
- Comments on `GSE181919` `NL` conditionality: ________________________________________________

### 9.5 Overall Recommendation

- Overall assessment of the addendum evidence: ________________________________________________
- Should any canonical cluster classification be downgraded or withheld? Yes / No / Cannot assess — insufficient evidence: ____________________
- If yes, which clusters and why: ________________________________________________
- Claims that must remain withheld: ________________________________________________
- Priority additional evidence: ________________________________________________
- Overall recommendation: ________________________________________________
- Additional comments or dissenting views: ________________________________________________

### 9.6 Reviewer Attestation

I confirm that:

- [ ] I am a qualified reviewer for the scope I have answered.
- [ ] I have disclosed all relevant conflicts of interest.
- [ ] I have not been instructed to reach a predetermined conclusion.
- [ ] My responses are my own independent scientific judgment.
- [ ] I understand that `Cannot assess — insufficient evidence` is an acceptable response.
- [ ] I have not treated PBL, `CD45+`, or `CD45−` as a normal reference.
- [ ] I have not imputed or approved a `safety_score` value.

Reviewer signature: ________________________________________________

Date (`YYYY-MM-DD`): ________________________________________________

---

## 10. Handoff Integrity and Dispatch Checks

### 10.1 Project-Side Integrity Statement

- No human review has been performed or simulated for Task 10D.126.
- No reviewer identity, response, confidence, or recommendation is pre-filled in this document.
- The preserved biological status remains `PARTIALLY BIOLOGICALLY SUPPORTED — broad-lineage marker support only`.
- The preserved review status remains `HUMAN SCIENTIFIC REVIEW PENDING`.
- PBL has not been substituted for normal tissue.
- `safety_score` has not been imputed, approximated, or computed from an invalid comparator.
- No cluster classification, label, endpoint, feature, or training-readiness state has been changed.
- This document is additive and is intended to remain uncommitted alongside the existing Task 10D.119–10D.126 work.

### 10.2 Pre-Dispatch Checks

- [ ] Bundle the existing Task 10D.112 handoff, Task 10D.95 readiness/questionnaire/template, Task 10D.96 audit, Task 10D.109 reassessment/matrix/gaps, this Task 10D.126 addendum, and the Task 10D.121 assessment/matrix/audit.
- [ ] Do **not** bundle HCC or NSCLC review materials as if they applied to HNSCC.
- [ ] Confirm the Task 10D.95 questionnaire retains the Task 10D.97 neutral Item 5 wording.
- [ ] Confirm the Task 10D.95 questionnaire and response template remain blank.
- [ ] Confirm this addendum's decision form remains blank.
- [ ] Attach a cover note explicitly stating that `safety_score` is unavailable, PBL is forbidden, and `GSE181919` is only a conditional future candidate.
- [ ] Confirm the reviewer has the required expertise and has signed the COI disclosure.

### 10.3 Return-Intake Checks

- [ ] Verify reviewer identity, qualifications, date, and COI disclosure.
- [ ] Confirm the reviewer documented the artifacts actually inspected and any unavailable materials.
- [ ] Confirm every answered question includes a selection, rationale, confidence, and follow-up.
- [ ] Preserve any declined or `Cannot assess — insufficient evidence` response verbatim.
- [ ] Check that no reviewer substituted PBL, `CD45+`, or `CD45−` for normal tissue.
- [ ] Check that no reviewer imputed or approved a `safety_score` value.
- [ ] Archive the signed response read-only without rewriting or sanitizing disagreements.
- [ ] Retain the preserved statuses until formal project governance evaluates the response alongside the remaining `GAP-HNSCC` actions.

---

## Appendix A — Source Anchors Used in This Addendum

| Source | Role in this addendum |
|---|---|
| `docs/task_10d_112_hnscc_human_reviewer_handoff.md` | Primary onboarding, expertise, reading order, and dispatch checklist; this addendum is a companion to it |
| `docs/task_10d_95_hnscc_human_review_readiness.md` | Canonical cluster summary, fraction counts, and readiness limits |
| `docs/task_10d_95_hnscc_human_review_questionnaire.md` | Full 11-item questionnaire; §7 here supplements it |
| `docs/task_10d_95_hnscc_reviewer_response_template.md` | Full blank response form; §9 here is a complementary addendum form |
| `docs/task_10d_96_hnscc_human_review_package_independent_audit.md` | Independent audit of the 10D.95 package; not re-audited here |
| `docs/task_10d_109_hnscc_scientific_evidence_reassessment.md` | Cluster-level diagnostics, T/NK evidence, case concentration, cell-count discrepancy |
| `docs/task_10d_109_hnscc_remaining_validation_gaps.md` | `GAP-HNSCC-01`–`11`; gap status and downstream impact |
| `docs/task_10d_121_hnscc_safety_score_normal_reference_assessment.md` | Primary `safety_score` and normal-reference evidence |
| `docs/task_10d_121_hnscc_safety_score_evidence_matrix.csv` | Machine-readable normal-reference eligibility |
| `docs/task_10d_121_hnscc_safety_score_audit.json` | Audited store values and fail-closed guards |
| `data/precomputed_features_hnscc.json` | `9`-row blocked HNSCC feature store |
| `data/hnscc_geo_fraction_manifest.csv` | `51` GSM libraries mapped to `18` `HN` case groups and fractions |
| `data/processed/qc_hnscc_leiden.json` | Local QC accounting (`151,680` → `143,441`) |
| `feature_engineering/provenance.py` | Programmatic PBL rejection guard |
| `docs/task_10d_87_hnscc_initial_biological_validation_report.md` | Baseline broad-lineage assessment |

---

**End of Task 10D.126 addendum. No review has been performed. Statuses preserved.**
