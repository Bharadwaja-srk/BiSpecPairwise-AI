# Task 10D.104 — Pairwise Data Contract

**Document date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Contract Status:** **Specification Only — Current Accepted Labels = `0`, Validated Comparisons = `0`** ([Task 10D.88A](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md))

---

## 1. Purpose and Baseline Preservation

This contract defines the strict schema, semantics, provenance, leakage-prevention, and split requirements for all data entering the BSPAI pairwise target-combination pipeline.

Consistent with [Task 10D.88A](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md), **zero (`0`) accepted pairwise labels and zero (`0`) validated comparison records currently exist**. Passing structural validation alone never grants scientific acceptance, and no synthetic labels, imputed missing biological values, or inferred clinical outcomes are permitted under this contract.

---

## 2. Input Feature Contract (Indication-Scoped 11-Feature Vector)

### 2.1 Canonical Feature Schema (`FEATURE_ORDER`)

Source of truth: `feature_engineering/feature_schema.py` and [docs/feature_manifest.md](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/feature_manifest.md). Every training, evaluation, and inference input must present **all 11 features in exact canonical order** with finite numeric (`float64`) values.

| # | Feature Name | Type | Domain / Range | Source Module & Inputs | Store Missing Policy | Training / Inference Policy |
|---:|---|---|---|---|---|---|
| 1 | `target_activity_1` | `float` | `[0, inf)` | `target_activity.py` (mean log-normalized expression of canonical `target1` in selected populations) | `NaN` | **Must be finite** (reject row if `NaN`/`Inf`) |
| 2 | `target_activity_2` | `float` | `[0, inf)` | `target_activity.py` (mean log-normalized expression of canonical `target2` in selected populations) | `NaN` | **Must be finite** |
| 3 | `single_ratio_max` | `float` | `[0, 1]` | `double_positive.py` (`max(P(e1 > T), P(e2 > T))`, default $T = 0.0$) | `NaN` | **Must be finite** |
| 4 | `single_ratio_min` | `float` | `[0, 1]` | `double_positive.py` (`min(P(e1 > T), P(e2 > T))`) | `NaN` | **Must be finite** |
| 5 | `double_positive` | `float` | `[0, 1]` | `double_positive.py` (`mean((e1 > T) & (e2 > T))`) | `NaN` | **Must be finite** |
| 6 | `safety_score` | `float` | `(-inf, inf)` | `safety.py` (`dx*dy/(dx+dy)` from `tumor - normal` per target) | `0.0` iff `dx+dy==0`; else `NaN` | **Must be finite** with verified non-PBL tissue comparator (`provenance.py`) |
| 7 | `pathway_similarity` | `float` | `[0, 1]` | `pathway.py` (Jaccard of loaded GMT pathway sets) | `0.0` only with explicit source-unavailable/uncovered provenance | **Must be finite** with GMT SHA-256 recorded |
| 8 | `pathway_shared_count` | `float` | `[0, inf)` | `pathway.py` (integer count as float of shared pathways) | `0.0` only with explicit provenance | **Must be finite** |
| 9 | `gene_embedding_similarity` | `float` | `(0, 1]` | `gene_embedding.py` (`1 / (1 + d)` over Gene2Vec `dim_200_iter_9`) | `NaN` if gene missing | **Must be finite** with manifest SHA-256 recorded |
| 10 | `gene_embedding_distance` | `float` | `[0, inf)` | `gene_embedding.py` (Euclidean distance `d(x, y)`) | `NaN` if gene missing | **Must be finite** |
| 11 | `pearson_correlation` | `float` | `[-1, 1]` | `correlation.py` (single-cell Pearson `r` across $\ge 3$ cells) | `NaN` (<3 cells); `0.0` if zero variance | **Must be finite** |

### 2.2 Canonical Target Ordering & Symmetry Alignment

- Canonical target pair IDs follow `canonical_target_pair`: uppercase HGNC symbols sorted lexicographically and joined by `__` (`SYMBOL_A__SYMBOL_B`, e.g., `CTLA4__PDCD1`, never `PDCD1__CTLA4`), rejecting self-pairs (`A == B`) (`ml/labels/schema.py`, `ml/data/pairwise.py`).
- Order-sensitive features (`target_activity_1`, `target_activity_2`) **must correspond to the lexicographically sorted canonical pair** (`ml/evaluation/pilot.py:_canonical_feature_values` swaps `target_activity_1` and `target_activity_2` when source storage order differs from alphabetical order).

### 2.3 Feature Store Provenance Requirements

Every feature row attached to a training candidate must include machine-readable provenance (`nsclc_feature_store_v2.json` / `hcc_v2/feature_store.json` standard):
- Source dataset accession (`GSE131907`, `GSE156625`, `GSE164690`, `GSE205013`) and SHA-256 of the input expression matrix.
- Expression scale verification (`log1p(CP10k)` vs raw integer UMI; scale mixing is forbidden).
- Explicit cell-population selector and non-cluster biological validation status (`feature_engineering/provenance.py:population_annotation_status` forbids treating raw `leiden`/`louvain` IDs as validated cell types).
- Explicit normal-reference configuration (`validate_normal_reference_configuration` requires `adjacent_tissue` or `matched_tissue` and rejects peripheral blood / `PBL` as normal tissue).
- Patient-level aggregation metadata (number of contributing patients, excluded patients/specimens, equal patient weighting vs cell-pooled summary).
- Pathway GMT SHA-256 and Gene2Vec manifest SHA-256 (`gene2vec_manifest.json`).

---

## 3. Label Schema Contract: Positive, Negative, Tie, and Inconclusive

All label records are governed by `EndpointDefinition` and `LabelRecord` in `ml/labels/schema.py` (`ConfigDict(extra="forbid", strict=True)`).

### 3.1 Approved Endpoint Registry (`EndpointDefinition`)

Before **any** candidate label can carry a non-null `label_value`, the scientific owner must approve an entry in the endpoint registry:
- `endpoint_name`: non-empty unique identifier (e.g., prespecified clinical efficacy or experimental combination response endpoint).
- `endpoint_definition`: operational specification defining measurement scale, directionality (`higher_is_better` or `lower_is_better`), eligible patient population, treatment line, biomarker restriction, acceptable comparators, timepoint/follow-up cutoff, monotherapy vs combination-regimen attribution rule, and handling of censoring/missing results.
- `scientifically_approved`: must be `True`.
- `approval_reference`: non-empty written governance/protocol identifier.

### 3.2 Candidate Label Record (`LabelRecord`)

Required fields per record:
- **Identity & Scope:** `schema_version="1.0"`, unique `label_id`, canonical `target_pair` (`A__B`), `indication`, `dataset_id` (consistent with `DATASET_INDICATIONS`: `GSE131907 -> NSCLC`, `GSE156625 -> HCC`, `GSE205013 -> PDAC`, `GSE164690 -> HNSCC`), plus `source_metadata` preserving `program_id`, `drug`, `regimen`, and `clinical_trial_ids`.
- **Outcome & Status:** `label_value` (`float | int | bool | str | None`), `label_status` (`ACCEPTED`, `REJECTED`, `UNCERTAIN`, `PENDING_REVIEW`), `endpoint_name`, `endpoint_definition`.
- **Provenance & Independence:** `evidence_type`, `evidence_source` (traceable `http`/`https` URL or safe relative repo path), `evidence_identifier` (e.g., `NCT...`, `PMID:...`, FDA NDA/BLA ID), `evidence_date` (strict full ISO `YYYY-MM-DD`), `provenance_status` (`VERIFIED`, `PARTIAL`, `UNVERIFIED`, `CONFLICTING`), `evidence_quality` (`HIGH`, `MODERATE`, `LOW`, `NOT_ASSESSED`), `patient_group_id`, `study_group_id`.
- **Conflict & Anti-Leakage:** `conflicting_evidence` (`bool`), `conflict_notes`, `scientific_review_status` (`PENDING_REVIEW`, `APPROVED`, `REJECTED`), `scientific_review_reference`, `label_origin` (`CLINICAL_EVIDENCE` only; `EXPRESSION_DERIVED` is **rejected**), `label_feature_inputs` (must be disjoint from predictor `FEATURE_ORDER`).

### 3.3 Required Semantics for Positive, Negative, Tie, and Inconclusive Outcomes

| Outcome Category | Required `label_status` & `label_value` | Mandatory Evidence Criteria | Pairwise Training & Evaluation Handling |
|---|---|---|---|
| **Positive** | `label_status = ACCEPTED`; `label_value` = verified positive / superior endpoint value (e.g., binary `1` or verified higher quantitative efficacy metric under `EndpointDefinition`) | Passes `validate_label_provenance`; primary source establishes endpoint success/magnitude in compatible population, line, and regimen; `conflicting_evidence=False`; `scientific_review_status=APPROVED`. | Eligible for pairwise comparisons against lower-valued `ACCEPTED` records under the **identical** `endpoint_name` and `indication`. |
| **Negative** | `label_status = ACCEPTED`; `label_value` = verified negative / inferior endpoint value (e.g., binary `0` or verified lower efficacy metric, or protocol-verified trial failure on the prespecified primary efficacy endpoint) | Must be a **proven negative/failed outcome** under the *same* `EndpointDefinition` (e.g., completed/futility-stopped randomized trial failing primary efficacy endpoint with documented analysis population and comparator) — **never inferred from missing data, protocol-in-progress status, portfolio termination, or curation `REJECTED` exclusion**. | Eligible for pairwise comparisons against higher-valued `ACCEPTED` records (`A > B` or `A < B`). Mandatory to prevent one-class or approval-only bias. |
| **Tie** | `label_status = ACCEPTED` on both constituent records with equal `label_value` ($v_A = v_B$), producing `ComparisonDirection.EQUAL` and comparison `label_status = UNCERTAIN` | Both records independently satisfy `ACCEPTED` provenance under the same `EndpointDefinition`, and numeric outcome values are equal (or differ within prespecified equivalence margin if defined by protocol). | **Explicitly preserved as `EQUAL` / `UNCERTAIN` (`ml/labels/comparisons.py`); never assigned an arbitrary `A > B` or `A < B` order.** Excluded from binary directional difference vectors `(y in {0, 1})` unless a dedicated ordinal/tie-aware loss is explicitly specified and validated. |
| **Inconclusive / Unresolved** | `label_status = UNCERTAIN` or `PENDING_REVIEW`; `label_value = None` (or retained unaccepted until resolved) | Applies when primary results are unpublished/ongoing (e.g., recruiting Phase III registry snapshots), sources conflict (`conflicting_evidence=True`), regimen attribution is confounded by unseparated combination partners without control arm, subgroup/biomarker population is incompatible, or source dates/identifiers are incomplete. | **Strictly excluded from supervised training and directional comparison generation.** Never coerced to negative (`0`). |
| **Curation Exclusion (`REJECTED`)** | `label_status = REJECTED`; non-empty `exclusion_reason`; `label_value = None` | Out-of-scope modality/format (e.g., cytokine fusion, TGF-beta trap, TCR, self-pair), retrospective non-comparable design, or unverified single press release. | **Excluded from modeling.** Explicitly distinguished from a negative therapeutic outcome (`ml/labels/adapters.py`). |

---

## 4. Pairwise Comparison Record Contract

Source of truth: `ml/labels/schema.py:PairwiseComparisonRecord`, `ml/labels/comparisons.py`, and `data/training/nsclc_v2_3/dataset_schema.json`.

### 4.1 Record Schema (`PairwiseComparisonRecord` + Feature-Delta Table)

Each validated pairwise comparison between two distinct label records $A$ and $B$ requires:

| Field Group | Columns / Attributes | Type & Constraint |
|---|---|---|
| **Comparison Identity** | `comparison_id`, `schema_version="1.0"`, `group_id` | Non-empty unique string ID; `group_id` maps unordered pair + connected components |
| **Endpoint Binding** | `endpoint_id` / `endpoint_name`, `endpoint_definition` | Must exactly match both `label_a` and `label_b` and reference an approved `EndpointDefinition` |
| **Constituent Units** | `label_id_a`, `label_id_b`, `target_pair_1`, `target_pair_2`, `program_id_1`, `program_id_2`, `feature_row_id_1`, `feature_row_id_2` | `label_id_a != label_id_b`; `canonical_target_pair(1) != canonical_target_pair(2)`; same `dataset_id` & `indication` |
| **Direction & Label** | `comparison_direction` (`A_GREATER_THAN_B`, `A_LESS_THAN_B`, `EQUAL`), `label` (`int8`: `1` or `0` when oriented and unequal), `label_status` (`ACCEPTED` only if non-tied and valid) | Must match numeric comparison $v_A$ vs $v_B$; `EQUAL` cannot receive `label_status=ACCEPTED` or forced `0`/`1` |
| **Provenance & Exclusion** | `evidence_source_ids`, `source_url_1`, `source_url_2`, `exclusion_reason` | Traceable primary source IDs/URLs for both sides |
| **Feature Deltas (11)** | `feature_delta_<name>` for each of the 11 names in `FEATURE_ORDER` | `float64`, finite, computed strictly as $X_{\text{left}} - X_{\text{right}}$ in exact `FEATURE_ORDER` |

### 4.2 Collection & Mirrored-Row Invariants

- `validate_comparison_collection` enforces zero duplicate `comparison_id` values and zero duplicate unordered `(endpoint_name, min(label_id_a, label_id_b), max(label_id_a, label_id_b))` keys.
- When `ml/data/pairwise.py:build_pairwise` generates mirrored training rows:
  - Orientation 1: `pair1_minus_pair2` -> $\Delta X = X_A - X_B$, $y = \mathbb{I}(A \succ B)$
  - Orientation 2: `pair2_minus_pair1` -> $\Delta X = X_B - X_A$, $y = 1 - \mathbb{I}(A \succ B)$
  - **Both orientations must share the identical `comparison_id` and connected-component split group** so they can never span train and validation/test partitions.

---

## 5. Provenance and Evidence Requirements

Every accepted label must pass `ml/labels/provenance.py:validate_label_provenance` **and** carry an auditable evidence packet ([Task 10D.38 Gap Register](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_38_training_data_gap_register.md)):

1. **Primary Source Traceability:** Regulatory approval (FDA/NMPA/EMA label), ClinicalTrials.gov results record with snapshot date, or peer-reviewed clinical/experimental paper with `PMID`/`DOI`/`NCT` identifier and verbatim cited table/passage. Secondary landscape reviews, sponsor pipeline tables, or uncorroborated single press releases are insufficient for `ACCEPTED` status.
2. **Temporal Cutoff:** Full ISO `YYYY-MM-DD` `evidence_date` (partial `YYYY-MM` or range strings like `2021-2026` fail `validate_label_provenance`).
3. **Conflict Search & Adjudication:** `conflicting_evidence` checked across registries/literature; any unresolved contradiction keeps the record `PENDING_REVIEW` or `UNCERTAIN`.
4. **Feature Independence:** `label_origin == CLINICAL_EVIDENCE` (never `EXPRESSION_DERIVED`), and `label_feature_inputs` contains zero overlap with `FEATURE_ORDER` (`audit_independence`).

---

## 6. Grouping, Leakage Prevention, and Train/Validation/Test Split Strategy

### 6.1 Multi-Axis Grouping & Connected-Component Rule

The existing `ml/data/pairwise.py:group_split` helper groups **only** by `canonical_pair_id`. As documented in [Task 10D.38](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_38_pairwise_training_feasibility_report.md) and [Task 10D.88A](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_88a_pairwise_training_data_availability_audit.md), pair-only grouping is **insufficient** because observations share multiple overlapping axes.

Every observation and comparison must belong to a **connected component** formed by all of the following leakage edges:
1. Same `target_pair` (canonical `A__B` appearing in any comparison or across programs).
2. Same `program_id` / `drug` (e.g., `volrustomig` or `zenocutuzumab` across cohorts/histologies).
3. Same `study_group_id` (shared trial, master protocol, or shared control arm).
4. Same `patient_group_id` (overlapping or identical patient cohorts).
5. Same `evidence_identifier` or `evidence_source` (e.g., one FDA label or multi-cohort paper).
6. Both mirrored orientations (`pair1_minus_pair2` and `pair2_minus_pair1`) of any `comparison_id`.

Wait-to-deploy safeguard: `ml/labels/independence.py:audit_independence(..., split_assignments=...)` must report zero `issues`, zero `train_test_overlaps`, and zero `warnings` (`ready_for_independent_evaluation == True`) before any split is used.

### 6.2 Train / Validation / Test Split Strategy

1. **Pre-Designated External Test Cohort (Lock-Box Holdout):**
   - Before any model development or hyperparameter search, designate an **independent, externally sourced outcome-labeled test set** (distinct clinical studies/trials and/or independent expression cohort with no shared `target_pair`, `study_group_id`, `patient_group_id`, or `evidence_source` with the development pool).
   - If the claim is **generalization to unseen target pairs**, neither target pair of a test comparison may appear in any training comparison.
   - If the claim is **new-cohort / new-program generalization** within known pairs, state that narrower claim explicitly and enforce connected-component separation on `study_group_id`, `patient_group_id`, `program_id`, and `evidence_source`.
2. **Development Train / Validation Protocol (Inner CV):**
   - Partition the remaining development comparisons via **Connected-Component GroupKFold** (or Leave-One-Connected-Component-Out when independent group count is small, provided $\ge 4$ independent groups and non-degenerate classes exist).
   - **No row-level random split or fallback is allowed** (`cross_validation.py` and `pairwise.py` raise on invalid group requests).
   - **Inner-fold fitting rule:** Any pairwise `reference` vector $r$, feature standardization (if used by linear/MLP baselines), and hyperparameter tuning must be fitted strictly on the training split of each fold and evaluated on the held-out validation split.
3. **Infeasibility Guard:**
   - If an indication has $< 2$ valid unequal-label independent connected components, or if held-out folds systematically reduce to single-class labels (`auc = NaN`) or single-arm dominance, **stop and report training/evaluation infeasible** rather than relaxing grouping rules.

---

## 7. Data Validation and Reproducibility Requirements

- **Pre-Build Schema Gate:** Run Pydantic strict validation (`LabelRecord`, `EndpointDefinition`, `PairwiseComparisonRecord`) + `validate_label_provenance` + `validate_pairwise_comparison` + `validate_comparison_collection`.
- **Independence Gate:** Run `audit_independence` on the full labeled set and proposed partition map; require `ready_for_independent_evaluation == True`.
- **Feature Integrity Gate:** Verify exact `FEATURE_ORDER`, `float64` finiteness, zero `NaN`/`Inf`, and alignment of `target_activity_1/2` to alphabetical canonical pair order.
- **Reproducible Packaging:** Emit versioned immutable dataset directories (following the `data/training/nsclc_v2_3/` pattern: `clinical_program_evidence.csv`, `feature_program_mapping.csv`, `pairwise_comparisons.csv`, `program_exclusions.csv`, `endpoint_assessment.json`, `dataset_schema.json`, `reproducibility.json` with exact input/output SHA-256 hashes and command/seed provenance).

