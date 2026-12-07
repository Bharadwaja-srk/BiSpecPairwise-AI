# Task 10D.119 — Training Blocker Resolution Plan

**Document date:** 2026-12-07  
**Project:** BiSpecPairwise AI (BSPAI)  
**Current verdict:** **NO-GO — NO APPROVED ENDPOINT — 0/28 LABELS ELIGIBLE — NO EXTERNAL HOLDOUT**  
**Companion audit:** [`task_10d_119_pairwise_endpoint_label_eligibility.md`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_pairwise_endpoint_label_eligibility.md)  
**Eligibility matrix:** [`task_10d_119_pairwise_label_eligibility_matrix.csv`](file:///C:/Users/Bharadwaja/OneDrive/Desktop/BiSpecPairwise%20AI%20main/docs/task_10d_119_pairwise_label_eligibility_matrix.csv)

> [!CAUTION]
> This plan does not authorize training. Passing engineering tests (G9) never unlocks training. Every gate below must pass on audited artifacts, and no label, endpoint, identifier, or external result may be invented to accelerate the schedule.

---

## 1. Decision Summary

| Item | Current state | Earliest resolution class |
|---|---|---|
| Approved endpoint (G2) | None | Qualified scientific review |
| Eligible labels (G3/G4) | 0/28 | Review + primary-source extraction + new evidence for negatives |
| Validated comparisons (G5) | 0 | Depends on G2–G4 |
| Prediction unit (G1) | Undecided | Scientific-owner governance |
| Feature stores (G6) | NSCLC not validated; HCC review/blocked; HNSCC incomplete; PDAC absent | Human review + new data (HNSCC/PDAC) |
| Group metadata (G7) | 28/28 patient null; 12/28 study null; 6 duplicate pair groups | Partial metadata fix; rest needs review |
| External cohort (G8) | None | New external evidence |
| Engineering (G9) | Pass | Complete |
| Authorization (G10) | None | Governance, last |

**Earliest defensible training decision:** remain **NO-GO** until a scoped scientific package (G1–G4) is completed and independently reviewed **and** G6, G8, and G10 pass. No date can be defensibly estimated from current evidence.

---

## 2. Prioritized Dependency Plan

### Phase 0 — Preserve the fail-closed state (now)

| Action | Owner | Depends on | Gate | Class |
|---|---|---|---|---|
| Keep `models/` empty; keep serving at `503`; keep training gates fail-closed | Engineering | none | G9/G10 | Computational |
| Freeze the current proposal, comparisons, and feature-store hashes as the audit baseline | Data steward | none | G4/G6 | Computational |
| Record this audit's 0/28 result and the matrix as the reference snapshot | Data steward | none | G3/G4 | Computational |

**Exit criterion:** baseline hashes and the matrix are recorded; no data or model state changes.

---

### Phase 1 — Metadata-only cleanup (parallel, non-gating)

These actions can reduce G4/G7 noise **without** changing biological meaning, but they cannot make any record eligible.

| Action | Records | Owner | Depends on | Gate |
|---|---|---|---|---|
| Add source-grounded study IDs to a **new versioned proposal** (not in-place) | 01 `NCT02609776`, 07 `NCT05984277`, 14 `NCT03631706`, 17 `NCT04444167`, 19 `NCT05775159` | Data steward | Source re-check | G4/G7 |
| Normalize exact ISO dates where the primary source supplies one | 07, 14 already exact; others only month/range | Data steward | Source lookup | G4 |
| Populate `evidence_type` and `evidence_identifier` from already-cited sources | Records with explicit FDA/PMID/NCT references | Data steward | Source verification | G4 |
| Split composite source records | 03 HARMONi-2/3; 04 NSCLC KN046 phase II/III | Data steward | Source separation | G4 |
| Record HCC per-pair coverage/exclusions in versioned provenance | HCC store | Data steward | none (values already present) | G6 metadata |
| Regenerate the eligibility matrix from the versioned proposal | All | Engineering | Above | G3/G4 |

**Exit criterion:** a superseding proposal version has accurate metadata, but still **0 accepted labels** and **no endpoint**. G4 remains blocked until scientific review.

**Do not:** assign patient IDs, invent a study ID for 02/03/04/12/18/22/24, or mark `provenance_status=VERIFIED` without primary-source confirmation.

---

### Phase 2 — Scientific governance: G1 + G2 (critical path)

| Action | Owner | Depends on | Gate |
|---|---|---|---|
| Choose one prediction unit: `(program, indication)` or `(target_pair, indication)` | Scientific owner | Phase 1 packet | G1 |
| Define combination-regimen attribution rule and deployment claim | Scientific owner | Above | G1 |
| Select **one indication** for a scoped pilot (see Section 3) | Scientific owner | G1 | G1 |
| Approve one `EndpointDefinition`: scale, directionality, population, line, biomarker restriction, comparator, timepoint, censoring/missingness, approval reference | Scientific owner + qualified reviewer | G1 | G2 |

**Exit criterion:** a versioned `EndpointDefinition` with `scientifically_approved=true` and non-empty `approval_reference`, plus a written G1 unit/claim record.

**Why this is first:** without G1 and G2, no label value or comparison can be validly created. Extracting outcomes before the endpoint is approved would invite post-hoc endpoint selection.

---

### Phase 3 — Label curation and review: G3 + G4

| Action | Records | Owner | Depends on | Gate |
|---|---|---|---|---|
| Extract primary-source outcomes under the approved endpoint | Tier A: 01, 02, 13, 15, 16, 17, 26 | Qualified reviewer | G2 | G3/G4 |
| Verify a genuine negative/failed outcome under the same endpoint | None currently | Qualified reviewer | G2 | G3 (critical) |
| Assign `label_value`, `evidence_type`, `evidence_identifier`, full ISO `evidence_date`, `provenance_status=VERIFIED`, `evidence_quality`, conflict adjudication | Tier A | Qualified reviewer | G2 | G4 |
| Record `scientific_review_status=APPROVED` with a review reference | Tier A | Scientific owner | Above | G4 |
| Keep Tier B maturity-only records out of efficacy labels unless outcomes are obtained | 05, 06, 07, 08, 19, 21, 25, 27, 28 | Qualified reviewer | G2 | G3 |
| Keep Tier C composite records out until split | 03, 04 | Data steward | Phase 1 | G3 |
| Keep Tier D out of scope | 22, 23 | Scientific owner | Scope decision | G3 |
| Keep Tier R rejected; never coerce to negative | 09, 10, 11, 12, 14, 18, 20, 24 | Scientific owner | none | G3 |

**Exit criterion:** at least one `ACCEPTED` positive and one `ACCEPTED` negative label under the identical approved endpoint, with 100% provenance-valid and approved review references. Ties, if any, remain `EQUAL`/`UNCERTAIN`; inconclusive records stay out.

**Hard rule:** a rejected curation record is not a negative outcome. Missing data, ongoing trials, and portfolio termination are not negative labels.

---

### Phase 4 — Comparisons and independence: G5 + G7

| Action | Owner | Depends on | Gate |
|---|---|---|---|
| Build `PairwiseComparisonRecord`s with explicit direction and endpoint binding | Engineering + reviewer | G2/G3/G4 | G5 |
| Run `validate_pairwise_comparison` and `validate_comparison_collection` | Engineering | Above | G5 |
| Complete `study_group_id` for the scoped records | Data steward | Phase 1 | G7 |
| Use `patient_group_id` only if a verified subject-level linkage exists; otherwise leave null and document why | Data steward | Source evidence | G7 |
| Resolve duplicate `(indication, pair)` groups into independent program records or accept them as one component | Scientific owner | G1 | G7 |
| Build connected components and require ≥4 independent components with both classes | Engineering | G1/G3 | G7/G8 |

**Exit criterion:** >0 validated non-tied comparisons, zero duplicate keys, and a connected-component graph with no leakage. If fewer than 4 independent components exist, stop and report infeasibility rather than relaxing grouping.

---

### Phase 5 — Feature-store and biological validation: G6 (long lead)

| Indication | Action | Owner | Depends on | Correctable computationally? |
|---|---|---|---|---|
| NSCLC | Complete marker screening / qualified human review; preserve `NOT BIOLOGICALLY VALIDATED` until evidence changes | Qualified reviewer | New evidence | No |
| HCC | Complete human review; resolve the two tied phase-rank pair groups at the **label** layer; document per-pair patient coverage | Qualified reviewer | G2/G3 | Partly metadata; tie needs review |
| HNSCC | Obtain a normal head-and-neck reference or approve an alternative `safety_score` definition; resolve PBL/CD45 provenance; decide LGR5 coverage | Scientific owner + new data | New reference | No (no imputation) |
| PDAC | Keep out of biological scope; only if scope is explicitly expanded, build a full-gene feature store and normal reference | Scientific owner | Scope decision | No |

**Exit criterion:** the selected indication's store has `training_ready=true`, zero provenance issues, finite canonical 11-feature vectors, and an approved biological-validation status. No missing biological value is imputed.

---

### Phase 6 — External evaluation cohort: G8 (long lead, independent of modelling)

| Action | Owner | Depends on | Gate |
|---|---|---|---|
| Identify an independent, outcome-labeled cohort with no shared pair/program/study/patient/source with the development pool | Scientific owner | G1/G2 | G8 |
| License/access, stage, and lock it before any fitting or hyperparameter search | Data steward | Above | G8 |
| Verify zero overlap and document the claim (unseen pair vs new cohort/program) | Engineering | Above | G8 |
| If no cohort can be obtained, stop and report that external evaluation is infeasible rather than substituting internal holdout | Scientific owner | Above | G8 |

**Exit criterion:** a locked external cohort with zero leakage overlap and a written claim scope.

---

### Phase 7 — Authorization and training: G10

| Action | Owner | Depends on | Gate |
|---|---|---|---|
| Re-run `evaluate_repository_readiness` and the Task 10D.116 audit on the final artifacts | Engineering | G1–G9 | G9 |
| Obtain written scientific-owner authorization naming the indication, endpoint, prediction unit, and evaluation claim | Scientific owner | G1–G9 | G10 |
| Only then run `train_pairwise_xgboost` on the approved dataset | Engineering | G10 | Training |

**Exit criterion:** `verdict=READY`, `training_authorized=true`, and a signed authorization reference. Until then, no fit.

---

## 3. Which Indication Is the Earliest Candidate?

No indication is currently close, but the constraints differ:

| Indication | Advantage | Binding blocker | Earliest role |
|---|---|---|---|
| **NSCLC** | Most records (15), 8 complete feature pairs, strongest regulatory sources | **Not biologically validated**; 11 programs map to 8 pairs (pseudo-replication); no external cohort | Best source of a **scoped efficacy pilot** after G1/G2 and biological review |
| **HCC** | 9 complete feature pairs; 14 tumor patients; partially supported biology; two outcome-bearing programs | Only 2 eligible pair groups tied at the same phase rank; human review pending; no external cohort | Best candidate for a **small-N feasibility** review, but likely below the ≥4-component threshold |
| **HNSCC** | 4 pending labels; partially supported broad-lineage biology | `safety_score` missing 9/9; LGR5 outside feature universe; no external cohort | Not viable until a normal reference exists |
| **PDAC** | — | No feature store; biological validation out of scope | Excluded |

**Recommendation:** do not choose an indication by label count alone. Choose the indication for which the scientific owner can approve a defensible endpoint and obtain at least one verified positive **and** one verified negative under it. If that cannot be done for any indication, the correct outcome is to remain NO-GO.

---

## 4. Critical Path

```
Phase 1 (metadata cleanup)
        │
        ▼
G1 prediction unit + attribution ──► G2 approved endpoint
        │                                   │
        └──────────────┬────────────────────┘
                       ▼
             G3/G4 accepted labels + review
                       │
                       ▼
                 G5 comparisons
                       │
                       ▼
             G7 independent components
                       │
        ┌──────────────┴──────────────┐
        ▼                             ▼
 G6 feature-store validation     G8 external cohort
        └──────────────┬──────────────┘
                       ▼
                 G10 authorization
                       │
                       ▼
                 Training (only now)
```

Long-lead items: **G2** (scientific decision), **G6** (human review/new data), **G8** (new external cohort). These should start in parallel with Phase 1, because engineering cannot shorten them.

---

## 5. What Each Review Candidate Still Needs (Summary)

| Tier | Records | Minimum evidence packet before review can accept |
|---|---|---|
| A | 01, 02, 13, 15, 16, 17, 26 | Approved endpoint; primary-source outcome with population/line/comparator/timepoint; combination-attribution rule where applicable; full ISO date; verified provenance; signed review reference |
| B | 05, 06, 07, 08, 19, 21, 25, 27, 28 | Actual efficacy results, or an explicit decision to restrict to separate maturity analysis; record 07 needs a documented primary-endpoint failure before any negative label |
| C | 03, 04 | Split into single-study records first; then treat as A/B |
| D | 22, 23 | Scope change + PDAC feature store + endpoint + review; not under current scope |
| R | 09, 10, 11, 12, 14, 18, 20, 24 | Corrected construct/pair semantics or independent primary evidence; never a negative outcome |

---

## 6. Stop Conditions

The project must **not** proceed to training if any of the following remains true:

1. No approved `EndpointDefinition` with an approval reference (G2).
2. Fewer than one accepted positive **or** fewer than one accepted negative label under the identical endpoint (G3).
3. Any accepted label fails provenance or lacks approved review (G4).
4. Fewer than 4 independent connected components, or a fold collapses to one class (G7/G8).
5. The selected feature store is not `training_ready` or its biological validation is unresolved (G6).
6. No independent external outcome-labeled cohort is locked (G8).
7. No written scientific-owner authorization (G10).

In any of these cases, the defensible outcome is an explicit **NO-GO / infeasible** report — not a relaxed split, an invented label, an imputed feature, or a substituted internal metric.

---

## 7. Final Statement

The engineering pipeline is ready; the **scientific evidence is not**. The repository has **0 eligible labels, 0 approved endpoints, 0 validated comparisons, and no external outcome-labeled cohort**. The earliest defensible training-readiness decision is therefore:

> **Remain NO-GO. Re-open the decision only after a scoped G1–G4 package for one indication has been completed and independently reviewed, and only if G6, G8, and G10 can also pass.**

No model was trained, no metrics exist, and no accuracy is claimed.
