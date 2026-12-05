# Model Evaluation Status

**Current status: no current model evaluation has been performed.** The
current pilot command reports assembly and fold feasibility only; it does not
fit a model or calculate metrics. Current assembly has 10 complete feature
attachments and 14 valid unequal-rank comparisons, all NSCLC. See
[`pilot_v3_reconciliation.md`](pilot_v3_reconciliation.md).

The values in `docs/pilot_v3_lopo.json` (pairwise 0.823, pointwise 0.813,
dummy 0.500) are preserved historical values from the 2026-10-16 pilot
snapshot. They have not been reproduced against the current complete-only
assembly. They are not current accuracy or performance results.

The following sections preserve older historical checks for traceability;
their stated inputs and counts should not be read as the current four-store
assembly.

## Historical checks retained

1. **Evaluation protocol on synthetic fixtures** (seed 7, 16 rows / 8 pairs /
   ranks {0:3, 1:7, 2:5, 4:1}, rank-correlated signal + noise; script in temp,
   NOT committed as evidence):
   - Leave-one-pair-out over 8 pairs; reference recomputed on train folds only.
   - Held-out concordance over 86 cross-rank row pairs:
     pairwise-XGB **0.686**, pointwise-XGB **0.756**, dummy-0.5 **0.500**.
   - The protocol executes correctly AND shows pairwise learning does NOT
     automatically beat pointwise — superiority must be earned on real data,
     never assumed from the paper.
2. **Real biological features (HNSCC raw, 151,680 cells):** all 8 eligible
   pairs computed end-to-end (expression 6 + embeddings 2 = 8/11 real;
   safety NaN, pathways 0.0). Double-positive ranges 0.0011–0.1425;
   correlations −0.0643 to +0.3405 — biologically plausible spreads, validated
   ranges, no fabrication.

## Historical accuracy verdict: NOT ESTIMABLE on real data

Under the adopted indication-matched policy, HNSCC features attach only to the
2 HNSCC clinical rows — same pair (PDCD1–CTLA4), single rank → **zero valid
comparisons**. The remaining 14 rows have no indication-matched expression
features (NSCLC/HCC unprocessed; PDAC has a 200k HVG input and a separate
verified PCA test output, but no verified clustering or feature store —
Docker-gated). Training a ranker on
mismatched-tumor features would violate policy and produce a misleading number,
so no real model was fitted and no real accuracy exists to report.

## What accuracy testing requires (in order)

1. Docker re-enabled; separately versioned PDAC clustering, plus HCC/NSCLC
   processing with QC reports. The verified PDAC PCA test output is documented
   in `data/processed/experiments/pdac_200k_pca_report.json`; do not rerun PCA
   just to refresh status or overwrite the canonical input.
2. Indication-matched feature rows for all 16 eligible rows (+GMT decision).
3. Leave-one-pair-out pilot per `docs/pilot_readiness.md` (exploratory only).
4. Only then do concordance/AUC numbers become legitimate — reported with
   fold tables, baselines, and the n=8-pairs limitation. Paper's 89.29% is
   not our result under any circumstance.
