# Task 10D.112 — HCC Human Scientific Reviewer Handoff Package

**Dataset under review:** Hepatocellular Carcinoma (HCC) — GEO `GSE156625` (Sharma et al., *Cell* 2020)  
**Authoritative scientific status (preserved):** **`PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING`**  
**Review status:** **`HUMAN SCIENTIFIC REVIEW PENDING`**  
**Document role:** External reviewer onboarding guide, authoritative reading sequence, neutral question summary, limitation disclosures, and sharing checklist. **This handoff document is a coordination artifact only; it does not perform biological validation, adjudicate cluster identity, or substitute for qualified human review.**

---

## 1. Purpose, Review Separation, and Governance Rules

This handoff package prepares an independent qualified review of BSPAI's single-cell transcriptomic biological assessment for **HCC (`GSE156625`) only**.

- **Separate disease review requirement:** HCC must be assessed **independently** from HNSCC (`GSE164690`), NSCLC (`GSE131907`), and PDAC (`GSE205013`). Do **not** combine HCC conclusions or evidence limits with other cancer indications; disease biology, tissue composition (`Tumor` / `Adjacent-normal` / healthy donor `HN1`), count-matrix provenance (`73,589 × 33,694`), and external reference structure (`GSE149614`) differ fundamentally across cohorts.
- **Bounded scope of the decision:** The current classification (`PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING`) reflects operational broad-lineage transcriptomic marker concordance in selected clusters under frozen screening rules (`Task 10D.73 v4` / `Task 10D.86`). It does **not** certify the `21`-cluster Leiden partition as a validated cell-type taxonomy, establish malignancy, validate protein/functional activity, or authorize target-pair ranking or supervised model training.
- **Independent judgment and acceptable non-assessment:** You are asked to evaluate the supplied evidence independently without presupposed conclusions. For every questionnaire item, selecting **`Cannot assess — insufficient evidence`** is explicitly valid and encouraged wherever documentation, external comparators, or reproduction inputs are insufficient.
- **Blank template safeguard:** All questionnaires and reviewer response forms in this package are **completely blank** (`0` preselected choices; zero reviewer names, dates, or signatures pre-filled). A formal review record exists only once completed and signed by you.

---

## 2. Required Specialist Reviewer Expertise & Independence

To evaluate this HCC package rigorously, the reviewer (or multi-expert panel) must be independent of the BSPAI project team, disclose relevant conflicts of interest, and cover the following domains:

| Expertise Domain | Specific Competencies Required for This HCC Review |
|---|---|
| **Hepatopathology** | Histopathological distinction of hepatocellular carcinoma from non-malignant/adjacent-normal liver parenchyma, cholangiocytes, hepatic stellate cells / cancer-associated fibroblasts, and liver sinusoidal vs vascular endothelial compartments. |
| **Liver Cancer Biology** | HCC intratumoral heterogeneity, patient-specific transcriptional programs vs technical batch effects, tumor-microenvironment immune infiltration, and awareness that tumor-section origin + hepatocyte RNA (`ALB`, `FABP1`, `TTR`, `ASGR1`, `APOB`, `CYP3A4`) do not prove malignancy without orthogonal evidence (e.g., CNV/genomics/histology). |
| **Single-Cell Transcriptomics & Computational Biology** | `10x` scRNA-seq QC, raw UMI count vs normalized CP10k/`log1p` scale, `obs.n_counts` denominator provenance (`19,852`-gene vs `33,694`-gene), clustering stability diagnostics (`ARI`, negative sampled silhouette `-0.001`), operational marker-screen threshold sensitivity (`60%` cap vs `59.9%`), and cross-study concordance limits (`GSE156625` vs `GSE149614`). |
| **Hepatic / Tumor Immunology *(recommended complement)*** | Evaluation of `T`, `NK`, `NKT`, `Treg`, and `B`/plasma lineage marker overlap (`CD3D/E/TRAC` vs `NKG7/GNLY`) when external reference annotations pool `T/NK`. |

---

## 3. Authoritative Package Manifest and Strict Reading Order

Review the primary governance and evidence documents in the order below so that authoritative current definitions (`Task 10D.86` / `Task 10D.73 v4`) frame earlier exploratory or historical records.

### Tier 1 — Authoritative Package (Read in This Exact Order)

| Order | Document Path | Role in Review | Critical Scope / Provenance Note |
|---:|---|---|---|
| **1** | `docs/task_10d_112_hcc_human_reviewer_handoff.md` | **This handoff guide** | Sets review boundaries, reading order, limitations, and intake checklist. |
| **2** | `docs/task_10d_103_hcc_human_review_readiness_report.md` | **Package readiness & scope brief** | Summarizes bounded readiness (`READY TO SHARE`), expertise needed, and missing `GSE149614` reproduction files (`9,676` B). |
| **3** | `docs/task_10d_86_hcc_final_biological_validation_and_human_review.md` | **Authoritative consolidated evidence report** | Primary quantitative record: `73,589` cells, `21` clusters (`5 Supported`, `8 Partially supported`, `5 Ambiguous`, `3 Not assessable`, `0 Unsupported`), `HN1` handling (`388` cells excluded from `14` HCC patient denominators), verified SHA-256 hashes, and `11` prohibited claims (`28,307` B). |
| **4** | `docs/task_10d_73_hcc_marker_panel_v1.md` & `docs/task_10d_73_hcc_validation_criteria.md` | **Screening panel & frozen operational criteria** | Defines the `54`-symbol positive marker panel across `10` broad lineages (no exclusion markers) and `v1.1` frozen thresholds (`20%`, `1.2×`, `20 pp`, `70%`, `60%`). (`21,300` B & `7,208` B). |
| **5** | `docs/task_10d_108_hcc_scientific_evidence_reassessment.md`, `docs/task_10d_108_hcc_claim_evidence_matrix.csv`, & `docs/task_10d_108_hcc_remaining_validation_gaps.md` | **Independent AI-assisted reassessment & gap register** | Cross-examines all `21` clusters, `50` claim rows (`CLM-001`–`CLM-050`), `T/NK` conflicts, clusters `15`/`17–20` patient concentration, and `20` prioritized validation gaps (`28,222` B, `17,853` B, `18,756` B). Explicitly **not** human review. |
| **6** | `docs/task_10d_110_three_dataset_human_review_coordination_audit.md` *(Section 4 & Sections 6–13)* | **Cross-dataset governance & coordination audit** | Verifies HCC questionnaire neutrality, blank response template, separation from NSCLC/HNSCC, and audit compliance (`46,005` B). *(Inspect HCC and cross-dataset governance sections only; do not cross-apply NSCLC/HNSCC scientific findings.)* |
| **7** | `docs/task_10d_103_hcc_human_review_questionnaire.md` | **Structured assessment questions (`Items 1–11`)** | Neutral `11`-item questionnaire (`5,744` B). Remain blank until you respond. |
| **8** | `docs/task_10d_103_hcc_reviewer_response_template.md` | **Official blank response form** | Structured form capturing reviewer identity, COI, itemized responses (`Supported` / `Partially supported` / `Not supported` / `Cannot assess — insufficient evidence`), confidence, and sign-off (`3,794` B). |

### Tier 2 — Additional Local Context & Historical Documents *(Inspect Only If Deeper Traceability Needed)*

- `docs/task_10d_73_hcc_final_biological_validation_report.md` (`26,798` B), `docs/task_10d_74_hcc_remaining_limitations_and_review_readiness.md` (`22,133` B), `docs/task_10d_76_hcc_final_biological_validation_decision.md` (`25,850` B) — detailed `v4` report, count-provenance deep dive, and prior consolidated decision.
- **Historical / superseded records (label clearly if provided):** `docs/task_10d_70_*`, `docs/task_10d_71_*`, `docs/task_10d_72_*`, and `docs/task_10d_75_hcc_qualified_human_scientific_review.md` predate the corrected `Task 10D.73 v4` (`HN1`-excluded) criteria and `Task 10D.86` consolidated audit; **do not** use their earlier counts or historical tables in place of `Task 10D.86`.
- **Supporting data artifacts (read-only metadata / CSVs, large `.h5ad` optional):**
  - Canonical AnnData: `data/processed/experiments/hcc_canonical/hcc_bspai_2000hvg_pca50.h5ad` (`73,589 × 2,000`)
  - Raw-count reconstruction: `data/processed/experiments/hcc_raw_reconstruction/hcc_raw_counts_73589x33694.h5ad` (`73,589 × 33,694`) and `hcc_raw_counts_reconstruction_report.json`
  - Clustering output & sidecar: `data/processed/experiments/clustering_v1/hcc_clusters_v1.csv.gz` & `hcc_clustering_v1.json`
  - Sample/lineage crosswalks: `data/processed/hcc_v2/sample_patient_crosswalk.csv` (`58` library rows -> `14` HCC patients + `HN1`) and `cluster_lineage_map.csv` (`29` legacy author IDs `0`–`28` — same-study context only, **not** a numeric join to BSPAI's `21` Leiden clusters `0`–`20`).

### Explicit Disclosure of Missing / Non-Reproducible Files in Current Checkout

- **Absent `GSE149614` reproduction files:** Under the repository checkout, `reference_inputs/task_10d_73_gse149614_v1/` (containing retrieved `GSE149614` metadata/count matrices, crosswalk, script `reassess_local_hcc_clusters_v2.py`, and final `local_hcc_cluster_reassessment_v4.json`) is **absent**. While hashes and outcomes (`3 Agree`, `15 Partially agree`, `3 Cannot assess`, `0 Disagree`) are documented in `Task 10D.73`/`Task 10D.86`, independent computational recomputation of the `GSE149614` comparison is **not currently possible** from this checkout without restoring and re-hashing those inputs.

---

## 4. Neutral Summary of Scientific Questions Under Review

`docs/task_10d_103_hcc_human_review_questionnaire.md` presents **11 open-ended questions**. Every item permits four choices (`Supported` / `Partially supported` / `Not supported` / `Cannot assess — insufficient evidence`) plus free-text reasoning, evidence citations, confidence (`Low` / `Moderate` / `High`), and follow-up actions. No preferred answers are suggested below:

| Item | Topic | Neutral Scientific Question Posed to the Reviewer |
|---:|---|---|
| **1** | **Broad-lineage calls (`C7`, `C12`, `C13`, `C14`, `C15`)** | Assess the strength and limits of the evidence for the five broad-lineage calls (myeloid, B/plasma, two endothelial clusters, fibroblast/HSC) in light of the 54-gene panel, patient recurrence, tissue distribution, operational thresholds, and disclosed caveats. |
| **2** | **Partially supported clusters (`C0`, `C2`, `C5`, `C9`, `C17`–`C20`)** | Characterize what the reported marker patterns, cluster sizes (`369`–`12,982`), patient recurrence, and single-patient concentration establish or fail to establish for these four T-cell-pattern and four hepatocyte-pattern clusters. |
| **3** | **Ambiguous (`C4`, `C6`, `C8`, `C10`, `C11`) & Not-assessable (`C1`, `C3`, `C16`) clusters** | Evaluate what biological interpretation (if any) is warranted when T/NK panels conflict or overlap (`C4`, `C6`, `C8`, `C10`, `C11`), or when external reference comparators lack Treg (`C1`), mast (`C3`, `131` cells), or cholangiocyte/progenitor (`C16`, `89.5%` adjacent-normal) labels. |
| **4** | **T/NK distinction** | Evaluate what conclusions are defensible for overlapping T/NK lymphoid clusters given `GSE149614`'s pooled `T/NK` category and local marker overlap, and specify what additional evidence is needed to resolve T, NK, NKT, CD4, CD8, or Treg subsets. |
| **5** | **Single-patient concentration (`C18`, `C19`, `C20`)** | Assess what interpretation (e.g., cross-patient generalizability limits vs patient-specific states vs unresolved technical/biological causes) is supported for clusters `18` (`P15 99.5%`), `19` (`P8 99.5%`), and `20` (`P9 97.7%`). |
| **6** | **Threshold sensitivity & criteria (`C15`)** | Judge whether the `Task 10D.73 v1.1` criteria—including `C15` sitting at `59.9%` (`P2`) immediately below the `60%` concentration cap—are appropriately framed as operational screening rules rather than biologically validated cutoffs. |
| **7** | **`GSE149614` comparison & reproducibility limits** | Evaluate the scientific weight of the documented `GSE149614` concordance (`3 Agree`, `15 Partially agree`, `3 Cannot assess`, `0 Disagree`) given its broad marker-level scope, pooled `T/NK` label, `4`-site vs `Tumor/AdjN/HN1` tissue differences, unverified participant overlap, raw-detection-only scale, and missing reproduction files in checkout. |
| **8** | **Strength of overall biological interpretation** | Determine whether any biological claim stronger than broad transcriptomic marker concordance is justified, specifically addressing exact cell identity, malignancy, protein expression, functional state, and validity of the `21`-cluster partition. |
| **9** | **`HN1` handling & patient denominator** | Assess the separation of healthy donor `HN1` (`388` cells) from the `14`-patient HCC recurrence/concentration denominators and the distinction among `73,589` cells, `58` specimens (`patient_tumorsection`), and `14` HCC patients (`patientno`). |
| **10** | **Reproducibility & metadata provenance** | Evaluate the significance of exact `73,589`-cell ID/order/`sample_id` alignment alongside the missing `GSE149614` artifacts, historical pre-`10D.73` panel audit limit, and the `obs.n_counts` (`19,852`-gene) vs `33,694`-gene count discrepancy across `21,435` cells. |
| **11** | **Required additional evidence** | Distinguish essential evidence from optional follow-up required to resolve existing gaps (missing reproduction inputs, T/NK subtyping, orthogonal CNV/histology/protein assays, cross-patient cohorts, and clinical linkage). |

---

## 5. Dataset-Specific Evidence Limitations & Prohibited Interpretations

### Verified Evidence Limitations (Must Be Considered Together)

1. **Non-reproducible external reference comparison (`GAP-IR-01` / `GAP-IR-02`):** `GSE149614` input matrices, crosswalk, analysis script, and `v4` result JSON are absent from this checkout; current review relies on documented `Task 10D.73` / `Task 10D.86` records unless restored and SHA-256 verified. Normalized `GSE149614` values were never retrieved (`raw` detection fractions only).
2. **Unknown participant overlap (`GAP-IR-03`):** Distinct GEO accessions (`GSE156625` vs `GSE149614`) and non-matching patient labels do **not** establish participant independence; overlap remains unknown.
3. **`T/NK` pooling & absent minor-population comparators (`GAP-LR-01`–`04`):** `GSE149614` uses `6` broad labels with pooled `T/NK` and no Treg, mast, or cholangiocyte/progenitor classes, leaving clusters `4, 6, 8, 10, 11` (`Ambiguous`) and `1, 3, 16` (`Not assessable`) unresolved, and `0, 2, 5, 9` (`Partially supported`) without external T-subtype confirmation. The `54`-gene local panel also contains zero negative/exclusion markers.
4. **Patient concentration & threshold sensitivity (`GAP-PR-01`–`03`):** Clusters `18` (`99.5%` `P15`), `19` (`99.5%` `P8`), and `20` (`97.7%` `P9`) derive from `1` patient each (`>=20` cells); cluster `17` is `67.5%` `P7`; cluster `15` sits at `59.9%` `P2` (only `0.1` percentage points below the operational `60%` flag).
5. **Absence of orthogonal malignancy, protein, spatial, and clinical validation (`GAP-OV-01`–`04`):** No inferCNV/copyKAT, somatic mutation, IHC/CITE-seq protein, spatial transcriptomics, or clinical outcome data exist locally. All `57,254` `Tumor` cells carry tissue-section labels, not per-cell malignant status.
6. **Clustering geometry & count denominator caveats (`GAP-CT-01`–`02`, `Task 10D.66`):** Sampled Euclidean silhouette is `-0.001` (`seed stability ARI 0.741`, `cluster/sample AMI 0.337`); `obs.n_counts` sums `19,852` legacy features rather than the `33,694` reconstructed genes across `21,435` cells; `data/processed/hcc_v2/cluster_lineage_map.csv` maps `29` author Louvain IDs (`0`–`28`) and cannot be numerically joined to BSPAI's `21` Leiden clusters (`0`–`20`).

### Prohibited Interpretations (Explicitly Withheld by Governance)

- Do **not** represent the `21`-cluster Leiden partition as a validated liver/HCC cell-type taxonomy.
- Do **not** interpret `Supported` as confirmed fine cell subtype (e.g., B vs plasma in `C12`, CAF vs quiescent HSC in `C15`, arterial/venous/LSEC subtype in `C13`/`C14`), histopathological confirmation, or completed independent validation.
- Do **not** present `GSE149614`'s `3 Agree` calls as one-to-one cluster replication, label transfer, or participant-level independent cohort replication.
- Do **not** assert `GSE156625` and `GSE149614` have non-overlapping patients.
- Do **not** claim `T` vs `NK`/`NKT`/`Treg` identities are resolved anywhere in `C0`, `C1`, `C2`, `C4`–`C6`, `C8`–`C11`.
- Do **not** treat hepatocyte markers or `>99% Tumor`-section origin (`C17`–`C20`) as proof of malignant hepatocytes, nor assume single-patient clusters are automatically technical artifacts or automatically tumor-specific biology.
- Do **not** count `58` specimens (`patient_tumorsection`) or `73,589` cells as independent biological replicates (`14` HCC patients `P1`–`P11, P13–P15`, excluding healthy donor `HN1`).
- Do **not** extrapolate RNA detection to cell-surface protein abundance, functional target engagement, therapeutic safety/efficacy, or pairwise target-ranking readiness.

---

## 6. Practical Checklist for External Package Dispatch and Intake

### Pre-Dispatch Checks (Project Coordinator — Before Sending)

- [ ] Confirm package bundle is **HCC-only** (`Task 10D.86`, `10D.73 v1` panel/criteria, `10D.103` readiness/questionnaire/template, `10D.108` reassessment/matrix/gaps, `10D.110` cross-check sections, and this `10D.112` handoff). Exclude HNSCC and NSCLC review forms so assessments are never conflated.
- [ ] Verify SHA-256 hashes of all Tier 1 documents and verify `docs/task_10d_103_hcc_reviewer_response_template.md` and `docs/task_10d_103_hcc_human_review_questionnaire.md` contain **zero checked boxes or pre-filled reviewer metadata**.
- [ ] Include an explicit transmittal notice stating: *(a)* `GSE149614` files under `reference_inputs/task_10d_73_gse149614_v1/` are absent from this checkout (notify coordinator if restoration & re-hashing is requested for reproduction); *(b)* `"Cannot assess — insufficient evidence"` is explicitly valid on any item; and *(c)* review status remains `HUMAN SCIENTIFIC REVIEW PENDING` until a signed form is returned.
- [ ] Label historical files (`Task 10D.70`–`10D.72`, `Task 10D.75`) clearly as superseded if included for audit trail only.
- [ ] Record potential conflicts of interest and verify candidate reviewer independence across hepatopathology, HCC biology, and single-cell transcriptomics before transmission.

### Reviewer Return & Intake Verification (After Reviewer Submits)

- [ ] Verify reviewer identity block is completed as desired by the reviewer (name, affiliation, domain expertise/qualifications, review date, conflict-of-interest statement, and confirmation signature/acknowledgment — or explicit note of withheld optional identifiers).
- [ ] Confirm the reviewer listed exact files/versions inspected and noted unavailable materials (`GSE149614` reproduction inputs if unprovided).
- [ ] Confirm all `11` items (`Items 1–11`) carry an explicit selection (`Supported` / `Partially supported` / `Not supported` / `Cannot assess — insufficient evidence`), written rationale, and confidence rating (`Low` / `Moderate` / `High`), plus an overall recommendation.
- [ ] Archive the completed, immutable reviewer file separately **without editing or smoothing** original reviewer wording; keep biological classification `PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING` until formal project-governance evaluation determines whether evidence + reviewer findings justify retaining, downgrading, or conditioning further validation.
