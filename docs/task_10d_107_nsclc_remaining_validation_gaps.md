# Task 10D.107 — NSCLC Remaining Validation Gaps

**Audit date:** 2026-12-07  
**Scope:** Explicit identification of what additional evidence is needed for stronger biological conclusions. Derived from Task 10D.107 scientific evidence reassessment.  
**Authoritative decision (UNCHANGED):** NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED  
**Qualified human review status (UNCHANGED):** HUMAN SCIENTIFIC REVIEW PENDING  

---

## 1. Gap Taxonomy

| Gap Category | Count | Description |
|---|---:|---|
| **Panel Governance** | 5 | Marker panel scientific curation, approval, versioning |
| **Expression Screening** | 4 | C1–C3 execution prerequisites and execution |
| **Patient-Level Validation** | 3 | C4 formal assessment, crosswalk persistence, panel-expressing cells |
| **Independent Validation** | 3 | C7 reference download, harmonization, concordance |
| **Interpretation Adjudication** | 2 | C5 origin exceptions, patient concentration biology vs. artifact |
| **Orthogonal Evidence** | 3 | CNV/genotype, protein, spatial/functional |
| **Governance** | 2 | Qualified human review, scientific-owner authorization |

**Total identified gaps: 22**

---

## 2. Detailed Gap Registry

### 2.1 Panel Governance Gaps (Prerequisites for Any Screening)

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-PG-01 | **Marker panel v1 scientific reconciliation** | 52 declared vs 122/123 actual tokens; 315 literal `\n` sequences; malformed Markdown | Qualified human review to: (a) resolve token count discrepancy, (b) curate correct symbols/aliases, (c) decide composite entries (S100A8/A9), (d) fix formatting | All C1–C3 screening |
| GAP-PG-02 | **Symbol/description/Ensembl ID corrections** | FCER2 (CD23 vs CD21), AGER (RAGE vs AGTRAP), HDH (invalid), 6+ wrong Ensembl IDs (CD3D, CD3E, CD4, EGFR, TP53, EPCAM, RTKN2) | Expert curation with HGNC/NCBI Gene verification; versioned panel with corrected IDs | All C1–C3 screening |
| GAP-PG-03 | **RP/AC/CTD loci claim resolution** | 14 claimed in v1 Section 4; zero explicit symbols found in tables | Verify claim or remove; document actual non-protein-coding markers if any | Panel completeness |
| GAP-PG-04 | **Panel v2 candidate approval** | 18 accepted provisional, 102 ambiguous, 1 rejected, 2 unresolved — **not formally approved** | Scientific-owner + qualified NSCLC/single-cell reviewer approval of: panel scope, AGER/RTKN2 contextual use, FCER2/CR2 decision, HDH intent, thresholds | All C1–C3 screening |
| GAP-PG-05 | **Lineage coverage completeness** | v2 candidate intentionally incomplete (no CD4/CD8 subset markers, no NK subset, no exhausted T, no Treg, no GC B, no plasma-exclusive, no myeloid subsets, no AT1/AT2/airway/ciliated-exclusive, no endothelial subsets, no fibroblast-exclusive, no oligodendrocyte/microglia-exclusive, no malignant drivers) | Expert decision: accept incomplete core for focused screening OR expand to comprehensive panel | Biological interpretability of all 29 clusters |

### 2.2 Expression Screening Gaps (C1–C3 Execution)

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-ES-01 | **Resource preflight for bounded screening** | Host RAM 0.82 GiB available (94% load) < 1.0 GB safety floor | Wait for adequate RAM (>1 GiB available) OR use cloud/alternate compute; plan row-chunked CSR streaming (~5,000 rows/chunk, <100 MB) over `stage_filtered.h5ad` for approved markers only | C1–C3 execution |
| GAP-ES-02 | **Matrix/normalization choice authorization** | Three full-gene matrices available (raw, stage_qc, stage_filtered); stage_hvg has log1p(CP10k); canonical is scaled/clipped | Explicit authorization: use `stage_filtered.h5ad` (CSR int32 raw UMI, exact canonical alignment) with CP10k + log1p normalization for C1–C3; document provenance | C1–C3 execution |
| GAP-ES-03 | **C1 Per-gene detection fraction calculation** | NOT_RUN; requires approved panel + authorized matrix + resource preflight | Execute: for each approved marker in each cluster, compute fraction of cells with ≥1 UMI; threshold ≥20% | C2, C3, C8 |
| GAP-ES-04 | **C2 Panel prevalence + C3 Co-detection calculation** | NOT_RUN; depends on valid C1 results | Execute C2: ≥2 panel genes ≥20% detection; panel mean ≥1.2× comparison cluster. Execute C3: ≥2 panel genes same cell; pattern in ≥70% of patients (requires persisted crosswalk) | C4, C8 |

### 2.3 Patient-Level Validation Gaps (C4)

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-PV-01 | **Persisted 58/44 patient crosswalk** | Documented in Task 10D.90 report; Task 10D.91 did not independently re-fetch all 58 GSM records; not in canonical `obs` | Create versioned CSV: GSM accession, local sample alias, patient ID, tissue origin, evidence URL, repeated-sample rules; independent verification of all 58 GEO records; persist as canonical metadata | C3 (patient recurrence), C4, C8 |
| GAP-PV-02 | **Panel-expressing cell counts by patient** | C4 criterion requires ≥3 patients with ≥20 **panel-expressing cells** in expected direction; only cluster-membership counts exist | After C1–C3: compute per-cluster per-patient counts of cells expressing ≥1 approved panel marker; apply C4 thresholds | C4 formal assessment, C8 |
| GAP-PV-03 | **C4 expected-direction requirement** | C4 requires "expected direction ≥70%"; direction undefined without approved panel and biological hypothesis | Define expected direction per lineage panel (e.g., T-markers higher in T clusters vs non-T); document in panel specification | C4 formal assessment |

### 2.4 Independent Validation Gaps (C7)

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-IV-01 | **Independent reference dataset download** | 0 external NSCLC datasets local; 6 verified candidates (Lambrechts, Zilionis, Leader, Bischoff, Travaglini, LuCA/HLCA) | Download ≥1 compatible reference (recommend: Lambrechts E-MTAB-6149/6653 or Leader GSE154826 for tumor; Zilionis GSE127465 for immune/TME); verify accessions, metadata, annotations | C7 execution |
| GAP-IV-02 | **Reference harmonization and GSE131907 exclusion** | LuCA/HLCA include GSE131907; Travaglini is healthy-only | For any integrated atlas: exclude GSE131907-derived cells; harmonize gene symbols (HGNC), cell-type ontology, tissue labels, patient/donor metadata; document overlap | C7 independence claim |
| GAP-IV-03 | **C7 marker-panel concordance execution** | No cross-study comparison performed | Run approved marker panel on harmonized reference; compute enrichment in matching labels; report concordance/discordance with statistical support | C7 formal result, C8 |

### 2.5 Interpretation Adjudication Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-IA-01 | **C5 expected-origin exception adjudication** | 12 clusters flagged (>80% single origin); 0 exceptions adjudicated; 4 dissociation protocols confound interpretation | Qualified human review (thoracic pathology + single-cell expertise) to: (a) evaluate each flagged cluster, (b) weigh dissociation protocol effects, (c) decide expected-origin exceptions, (d) document rationale | C5 resolution, biological interpretation of clusters 5,11,12,15,17,18,19,21,23,24,25,28 |
| GAP-IA-02 | **Patient concentration: biology vs. artifact vs. batch** | 9 clusters >60% single-patient, <3 patients ≥20 cells; 4 dissociation protocols; mBrain/PE/tL/B/mLN origins | Expert review to: (a) distinguish metastatic biology from dissociation/patient batch effects, (b) assess whether single-patient clusters represent rare states vs. technical artifacts, (c) recommend inclusion/exclusion for downstream analysis | Biological interpretation, C4/C5 integration |

### 2.6 Orthogonal Evidence Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-OE-01 | **CNV/genotype malignant identity validation** | Same-study `Cell_subtype="Malignant cells"` relies on original inferCNV; 8 of 9 malignant/origin clusters 99.3%–100% single-patient dominated | Independent CNV analysis (inferCNV, copyKAT, or similar) on full cohort; validate malignant calls against patient-matched normal; exclude single-patient clusters from malignant inference without orthogonal support | Malignant identity claims, therapeutic target inference |
| GAP-OE-02 | **Protein-level validation (CITE-seq/IHC/spatial)** | RNA only; no protein, spatial, or functional data | Obtain CITE-seq (Leader GSE154826 has it), IHC, or spatial transcriptomics for key markers; correlate RNA detection with protein expression | Protein expression claims, therapeutic target validation |
| GAP-OE-03 | **Functional/clinical outcome association** | Zero accepted pairwise labels; no clinical endpoint (Task 10D.88A) | Identify genuine harmonized clinical outcome source; link clusters to outcomes in independent cohorts | Clinical utility, therapeutic target-pair inference |

### 2.7 Governance Gaps

| Gap ID | Gap Title | Current State | Required Action | Blocker For |
|---|---|---|---|---|
| GAP-GV-01 | **Qualified human scientific review** | HUMAN SCIENTIFIC REVIEW PENDING; no reviewer response found | Recruit qualified reviewer(s) with documented expertise in: NSCLC biology/pathology, single-cell transcriptomics, tumor immunology/TME, computational validation, patient/tissue/batch provenance; obtain verifiable response (identity, credentials, conflicts, date, comments, recommendation) | Formal biological validation decision change |
| GAP-GV-02 | **Scientific-owner authorization for screening** | No explicit authorization for C1–C3 execution | Scientific owner to: (a) approve panel v2 (or revised), (b) authorize matrix/normalization choice, (c) approve thresholds, (d) confirm resource preflight, (e) sign off on provenance | C1–C3 execution |

---

## 3. Gap Dependency Graph

```mermaid
flowchart TD
    PG1[PG-01: Panel v1 reconciliation] --> PG2[PG-02: Symbol/ID corrections]
    PG2 --> PG4[PG-04: Panel v2 approval]
    PG1 --> PG3[PG-03: RP/AC/CTD resolution]
    PG3 --> PG4
    PG4 --> PG5[PG-05: Lineage coverage decision]
    PG5 --> ES2[ES-02: Matrix/normalization auth]
    ES1[ES-01: Resource preflight] --> ES2
    ES2 --> ES3[ES-03: C1 execution]
    ES3 --> ES4[ES-04: C2/C3 execution]
    PV1[PV-01: Persisted 58/44 crosswalk] --> ES4
    PV1 --> PV2[PV-02: Panel-expressing cells by patient]
    ES3 --> PV2
    PV2 --> PV3[PV-03: C4 expected direction]
    PV3 --> C4[C4 formal assessment]
    IV1[IV-01: Reference download] --> IV2[IV-02: Harmonization/exclusion]
    IV2 --> IV3[IV-03: C7 concordance]
    ES3 --> IV3
    IA1[IA-01: C5 adjudication] --> C5[C5 resolution]
    IA2[IA-02: Patient concentration interpretation] --> BioInterp[Biological interpretation]
    OE1[OE-01: CNV validation] --> MaligIdentity[Malignant identity]
    OE2[OE-02: Protein validation] --> ProteinClaims[Protein claims]
    OE3[OE-03: Clinical outcomes] --> ClinicalUtility[Clinical utility]
    GV1[GV-01: Human review] --> Decision[Validation decision change]
    GV2[GV-02: Owner authorization] --> ES2
    C4 --> C8[C8 final classification]
    C5 --> C8
    IV3 --> C8
    PG4 --> GV2
```

**Critical path (minimum for any marker-based classification):**
`PG-01 → PG-02 → PG-04 → GV-02 → ES-01 → ES-02 → ES-03 → ES-04` (plus `PV-01` for C3/C4)

---

## 4. Minimum Evidence Package for "Partially Supported" Classification

To upgrade **any cluster** from `Not assessable` to `Partially supported`:

| Requirement | Gap(s) | Notes |
|---|---|---|
| Approved marker panel (versioned, curated) | PG-01, PG-02, PG-03, PG-04 | Scientific-owner + qualified reviewer sign-off |
| Resource preflight passed (≥1 GiB available RAM) | ES-01 | Or cloud/alternate compute |
| Authorized matrix + normalization | ES-02 | `stage_filtered.h5ad` + CP10k + log1p recommended |
| C1 detection fractions computed for cluster | ES-03 | ≥2 panel genes ≥20% detection in cluster |
| C2 panel prevalence met for cluster | ES-04 | Panel mean ≥1.2× comparison cluster |
| C3 co-detection computed (requires PV-01) | ES-04, PV-01 | ≥2 panel genes same cell in ≥70% patients |
| C5 origin flag adjudicated for cluster | IA-01 | Expert decision on expected-origin exception |
| Persisted 58/44 crosswalk available | PV-01 | Versioned CSV with independent GSM verification |

**Without C4 and C7:** Maximum achievable is `Partially supported` (per C8: failing ≥4 of 7 → Unassessable; passing C1–C3, C5, C6 = 3 passed, 4 unassessed → could be `Partially supported` if criteria allow).

**For `Supported` classification:** Additionally requires C4 pass + C7 concordance.

---

## 5. Resource and Timeline Reality Check

| Activity | Estimated Effort | Dependencies | Feasibility |
|---|---|---|---|
| Panel v1 reconciliation + v2 approval | 1–2 weeks expert time | Qualified reviewer availability | **High** — local evidence exists |
| Resource preflight (RAM) | Hours to days | Host load / cloud access | **Medium** — current 94% load |
| C1–C3 screening execution | 1–3 days compute | Approved panel + resources | **High** — bounded streaming feasible |
| 58/44 crosswalk persistence + verification | 2–5 days | GEO access + curation | **High** — data documented |
| Independent reference download + harmonization | 1–2 weeks | Data access (ArrayExpress/GEO/Synapse) | **Medium** — large downloads, format variation |
| C7 concordance execution | 3–5 days compute | Harmonized reference + approved panel | **Medium** |
| CNV analysis | 1–2 weeks | Compute + expertise | **Medium** |
| Qualified human review | 2–4 weeks | Reviewer recruitment + scheduling | **Low–Medium** — external dependency |
| Protein/spatial/clinical validation | Months | External data generation/access | **Low** — outside current scope |

---

## 6. Recommended Next Steps (Priority Order)

1. **Immediate (this project):** Document all gaps explicitly (this report); preserve Task 10D.84 decision; do not restart Task 10D.100 (stopped for time); do not mark Task 10D.101 complete.
2. **Short-term (if resources allow):** Obtain scientific-owner authorization for panel v2 scope; schedule qualified human review of panel; persist 58/44 crosswalk with independent GSM verification.
3. **Medium-term:** Execute bounded C1–C3 screening on `stage_filtered.h5ad` after panel approval + resource preflight.
4. **Medium-term:** Download and harmonize one independent tumor reference (Lambrechts or Leader) for C7.
5. **Long-term:** CNV analysis; protein validation; clinical outcome linkage; qualified human review of full evidence package.
6. **Decision gate:** **No change to NOT BIOLOGICALLY VALIDATED until** (a) approved panel + C1–C3 results, (b) C4 assessed on panel-expressing cells, (c) C7 concordance from independent reference, (d) qualified human review with verifiable response.

---

## 7. Explicit Non-Goals (Per Restrictions)

| Non-Goal | Reason |
|---|---|
| Restart exhaustive external marker research (Task 10D.100) | Stopped due to excessive time; local evidence used instead |
| Mark Task 10D.101 complete | Explicitly skipped; do not silently mark complete |
| Change Task 10D.84 authoritative decision | Decision remains NOT BIOLOGICALLY VALIDATED |
| Alter source data, matrices, metadata, cluster labels, existing decisions | Preservation required |
| Generate synthetic evidence, invented annotations, model training | Prohibited |
| Commit or push changes | Prohibited |

---

## 8. Summary: What Would Change the Decision

| Decision Change | Minimum Evidence Required |
|---|---|
| **NOT BIOLOGICALLY VALIDATED → PARTIAL EVIDENCE** | Approved panel + C1–C3 executed on ≥1 cluster + C5 adjudicated + persisted crosswalk + qualified human review of evidence boundaries |
| **PARTIAL EVIDENCE → BIOLOGICALLY VALIDATED** | Above + C4 pass on panel-expressing cells + C7 concordance from independent reference (GSE131907-excluded) + qualified human review endorsement of specific cluster identities + malignant identity validation (CNV) for tumor clusters |

**Current state:** 0 of the above satisfied. All 29 clusters remain `Not assessable`.

---

## 9. Preservation Statement

This gap assessment is a read-only synthesis of existing evidence from Tasks 10D.77–10D.100. No source data, matrices, metadata, cluster labels, marker panels, validation criteria, training labels, model artifacts, readiness decisions, or prior reports were modified. No model training, marker-expression calculation, reconstruction restart, external data download, commit, or push was performed. All worktree changes preserved.