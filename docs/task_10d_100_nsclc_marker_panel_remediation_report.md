# Task 10D.100 — NSCLC Marker Panel Remediation Report

**Date:** 2026-12-07
**Scope:** Marker-panel reconciliation and versioned candidate proposal. No C1–C3 screening, expression calculations, model training, source-data changes, cluster-label changes, or human-review simulation.

## Executive decision

The legacy panel is internally inconsistent: it declares 52 markers, while Section 2 contains 129 rows/122 unique tokens and the ambiguity table adds one distinct composite token, for 123 unique tokens overall. A corrected candidate panel v2.0 and auditable reconciliation CSV were prepared.

Decisions: **18 ACCEPTED provisional candidates, 102 AMBIGUOUS, 1 REJECTED composite token and 2 UNRESOLVED**. “Accepted” is marker-candidate curation only, not project approval or cluster validation. The 18-marker core is intentionally incomplete across the original lineage catalogue.

Exact feature-symbol presence is 18/18 in raw, stage-QC and filtered full-gene processed UMI matrices and 12/18 in the canonical 2,000-HVG matrix. These are feature-coverage findings only; expression was not analyzed.

**Screening: NOT CLEARED for formal C1–C3.** Scientific-owner approval and qualified human review remain pending. Task 10D.84 remains **NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — FURTHER INVESTIGATION REQUIRED** and **HUMAN SCIENTIFIC REVIEW PENDING**.

## Evidence reviewed

- docs/task_10d_84_nsclc_final_biological_validation_decision.md
- docs/task_10d_90_nsclc_biological_evidence_recovery_report.md
- docs/task_10d_90_nsclc_evidence_inventory.md
- Task 10D.91 reconciliation: C:/Users/Bharadwaja/Documents/Codex/2026-12-04/continue-bispecpairwise-ai-task-10d-14/outputs/task_10d_91_nsclc_evidence_reconciliation.md
- docs/task_10d_92_nsclc_human_review_addendum_v1.md
- docs/task_10d_92_nsclc_human_review_questionnaire_v2.md
- Task 10D.93 audit: C:/Users/Bharadwaja/Documents/Codex/2026-12-04/continue-bispecpairwise-ai-task-10d-14/outputs/task_10d_93_nsclc_human_review_package_final_audit.md
- docs/task_10d_98_nsclc_remaining_evidence_gap_assessment.md
- docs/task_10d_78_nsclc_marker_panel_v1.md
- docs/task_10d_78_nsclc_validation_criteria_v1_1.md
- docs/task_10d_79_nsclc_local_marker_screening_report.md
- docs/task_10d_79_nsclc_marker_screening_summary.csv
- docs/task_10d_79_nsclc_cluster_classifications.csv

## Count and formatting reconciliation

- v1 declares 52 markers.
- Section 2: 129 rows, 122 unique symbols.
- Ambiguity table: 14 rows, 13 unique tokens.
- Combined inventory: 143 rows, 123 distinct tokens.
- Task 10D.79 has 123 tokens, all NOT_RUN; its token list matches the panel tables including malformed RTKN2 row missing its final delimiter.
- The v1 file contains 315 literal backslash-n sequences and seven physical newlines. v2 uses normal Markdown line breaks and does not overwrite v1.
- The claim of 14 RP/AC/CTD loci cannot be reconciled to an explicit list of 14 symbols. No missing loci were invented.

## Symbol and identifier conflicts

- **FCER2:** v1 describes this as complement receptor type 2/CD21. Current human annotation identifies FCER2 as Fc epsilon receptor II/CD23 (NCBI Gene 2208; ENSG00000104921); CD21 is CR2 (NCBI Gene 1380; ENSG00000117322). They are distinct genes. Intended historical feature is UNRESOLVED; no substitution.
- **AGER:** official name is advanced glycosylation end-product-specific receptor/RAGE (NCBI Gene 177; ENSG00000204305). Angiotensin II receptor-associated protein is AGTRAP. The v1 description and ID were corrected. Peer-reviewed human lung evidence supports contextual AT1-associated use, not malignancy.
- **RTKN2:** v1 lists ENSG00000173316; current NCBI Gene 219790 cross-reference is ENSG00000182010. Human AT1 literature supports context-specific use, not exclusive identity.
- **HDH:** exact human symbol identity not established. HDC (histidine decarboxylase; ENSG00000140287) is present in all four feature indexes but is not substituted.
- **S100A8/A9:** rejected as one feature token because it is composite; individual S100A8 and S100A9 remain separate ambiguous entries.
- Other legacy IDs remain preserved but unverified; only accepted and special-case mappings were updated.

## Accepted marker interpretation

Candidates: CD2, CD3D, CD3E, CD3G, TRAC, MS4A1, CD79A, CD79B, CD14, TYROBP, COL1A1, DCN, EPCAM, SFTPC, MZB1, JCHAIN, AGER and RTKN2. Current human IDs and source links are in the reconciliation CSV and source inventory.

Specificity limits: T-lineage markers do not distinguish state/subset; B and plasma/secretory markers are not exclusive; CD14 is contextual and TYROBP broad innate; COL1A1/DCN are not fibroblast-exclusive; EPCAM does not identify malignant epithelium; AGER/RTKN2 are contextual human AT1-associated transcripts; SFTPC is AT2-associated. RNA does not prove protein expression, function, cancer identity or efficacy.

## Matrix coverage

Read-only h5py inspection examined file size, X shape metadata and var/_index; no expression values were read. Feature indexes contain unique symbols.

| Artifact | Shape | Bytes | Legacy tokens / 123 | Accepted / 18 |
|---|---:|---:|---:|---:|
| data/processed/nsclc_raw.h5ad | 208,506 × 29,634 | 2,680,903,530 | 121/123 | 18/18 |
| data/processed/nsclc.stage_qc.h5ad | 208,506 × 29,634 | 2,693,202,420 | 121/123 | 18/18 |
| data/processed/nsclc.stage_filtered.h5ad | 208,505 × 27,578 | 2,694,837,159 | 120/123 | 18/18 |
| data/processed/nsclc.h5ad | 208,505 × 2,000 | 3,482,003,494 | 83/123 | 12/18 |

The prior Section 2 denominator results remain raw 121/122, stage-filtered 120/122 and canonical 83/122. The composite is not a gene feature, so 123-token counts are not gene coverage. Exact missing tokens are in the panel and CSV.

## Formal screening readiness and remaining gates

- **No C1–C3 screening ran.** Task 10D.79 rows remain NOT_RUN; no detection fraction, normalized mean, co-detection or cluster score was generated.
- The 18-marker core is available in full-gene matrices but is not comprehensive and cannot classify every cluster.
- Full-gene artifacts contain processed UMI counts, not raw FASTQ/sequencing reads.
- Obtain scientific-owner and qualified NSCLC/single-cell reviewer approval of panel scope, AGER/RTKN2 and FCER2/HDH decisions, and thresholds. Then explicitly authorize a selected matrix/normalization and screening after resource preflight.
- C4 patient recurrence remains limited: persistent local crosswalk is 22 samples/12 patients. Task 10D.90 documents a 58/44 source-derived map, but Task 10D.91 did not independently re-fetch each GSM; Task 10D.98 preserves this qualification.
- C7 independent-reference concordance remains unassessed; no independent matrix was locally compared.
- Patient-concentrated clusters remain possible confounding observations, not proven artifacts. No cluster classification changed.

**Next task:** qualified human review of v2, then explicit scientific-owner approval. If approved, plan a bounded C1–C3 screen with a fresh resource preflight; keep C4 and C7 separate.

## Validation and preservation

- Parser checks passed for counts and exact Task 10D.79 token-list match.
- H5AD metadata checks passed for four artifact shapes, unique symbol indexes and coverage; X values were not read.
- Nomenclature/marker sources reviewed via HGNC, NCBI Gene, GEO and peer-reviewed lung/NSCLC literature (accessed 2026-12-07).
- Documentation-only task; no source-code tests were applicable. Whitespace scan on generated artifacts remains to run.
- Project Git status and git diff --check could not be verified because project path returned Permission denied; no Git mutation, commit or push attempted.
- No source data, features, cluster labels, readiness decision or prior report was modified.

## Deliverables

1. docs/task_10d_100_nsclc_marker_panel_remediation_report.md
2. docs/task_10d_100_nsclc_marker_panel_v2.md
3. docs/task_10d_100_nsclc_marker_reconciliation.csv
4. docs/task_10d_100_nsclc_marker_source_inventory.md

## Scientific references

- [GEO GSE131907](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907); Kim et al., [DOI](https://doi.org/10.1038/s41467-020-16164-1).
- Travaglini et al., [DOI](https://doi.org/10.1038/s41586-020-2922-4); Sikkema et al., [DOI](https://doi.org/10.1038/s41591-023-02327-2).
- Human AT1 marker paper, [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9882278/); Zilionis et al., [DOI](https://doi.org/10.1016/j.immuni.2019.03.009).
- Per-gene source links appear in the reconciliation CSV and source inventory.