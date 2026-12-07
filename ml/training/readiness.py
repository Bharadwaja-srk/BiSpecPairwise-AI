"""Executable G1-G10 pairwise training-readiness gates (Task 10D.104)."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.data.feature_contract import load_feature_store
from ml.data.pairwise import prohibit_stage_rank
from ml.data.pairwise_loader import (
    CanonicalPairwiseDataset,
    inspect_curated_label_proposal,
    inspect_versioned_training_package,
)
from ml.evaluation.splitting import connected_component_train_val_test_split
from ml.training.config import XGBoostHyperparameters


class TrainingReadinessError(RuntimeError):
    """Raised when one or more Task 10D.104 readiness gates block training."""

    def __init__(self, report: "TrainingReadinessReport") -> None:
        self.report = report
        summary = "; ".join(report.blockers[:5]) or "unspecified readiness failure"
        super().__init__(f"Pairwise training blocked ({report.verdict}): {summary}")


@dataclass(frozen=True)
class GateOutcome:
    gate_id: str
    name: str
    status: str  # "PASS" | "BLOCKED"
    details: str


@dataclass(frozen=True)
class TrainingReadinessReport:
    verdict: str  # "READY" | "BLOCKED"
    indication: str
    gates: tuple[GateOutcome, ...]
    counts: dict[str, Any]
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def is_ready(self) -> bool:
        return self.verdict == "READY"

    def to_dict(self) -> dict[str, Any]:
        return {
            "verdict": self.verdict,
            "indication": self.indication,
            "gates": [asdict(g) for g in self.gates],
            "counts": dict(self.counts),
            "blockers": list(self.blockers),
            "warnings": list(self.warnings),
        }


def check_training_readiness(
    dataset: CanonicalPairwiseDataset,
    *,
    hyperparameters: XGBoostHyperparameters | None = None,
    min_components: int = 4,
    n_cv_splits: int = 3,
    external_component_ids: Sequence[str] | None = None,
    require_external_cohort: bool = True,
    prediction_unit_reference: str | None = None,
    scientific_owner_authorization: str | None = None,
    target_column_name: str = "label_value",
) -> TrainingReadinessReport:
    """Evaluate Task 10D.104 gates G1-G10 strictly before any model fitting."""
    prohibit_stage_rank(target_column_name, context="check_training_readiness")

    gates: list[GateOutcome] = []
    blockers: list[str] = []
    warnings: list[str] = []

    def record_gate(gate_id: str, name: str, passed: bool, details: str) -> None:
        gates.append(GateOutcome(gate_id, name, "PASS" if passed else "BLOCKED", details))
        if not passed:
            blockers.append(f"{gate_id} ({name}): {details}")

    # G1: Prediction unit & claim governance
    g1_ok = bool(prediction_unit_reference and str(prediction_unit_reference).strip())
    record_gate(
        "G1",
        "Prediction Unit & Claim Definition",
        g1_ok,
        f"approved unit reference={prediction_unit_reference}"
        if g1_ok
        else "missing scientific-owner prediction unit / regimen attribution rule",
    )

    # G2: Scientifically approved EndpointDefinition
    ep = dataset.endpoint
    g2_ok = bool(ep is not None and ep.scientifically_approved and (ep.approval_reference or "").strip())
    record_gate(
        "G2",
        "Approved Common EndpointDefinition",
        g2_ok,
        f"endpoint={ep.endpoint_name} ref={ep.approval_reference}"
        if g2_ok and ep
        else "no scientifically approved EndpointDefinition registered",
    )

    # G3: Positive, negative, tie & inconclusive outcome curation
    n_pos = len(dataset.positive_labels)
    n_neg = len(dataset.negative_labels)
    n_acc = len(dataset.accepted_labels)
    g3_ok = n_acc >= 2 and n_pos >= 1 and n_neg >= 1
    record_gate(
        "G3",
        "Positive, Negative, Tie & Inconclusive Curation",
        g3_ok,
        f"accepted={n_acc} (positive={n_pos}, negative={n_neg}, ties={len(dataset.tie_comparisons)}, inconclusive={len(dataset.inconclusive_labels)})"
        if g3_ok
        else f"requires accepted positive AND negative labels (accepted={n_acc}, positive={n_pos}, negative={n_neg})",
    )

    # G4: Label provenance & scientific owner validation
    n_prov_valid = sum(1 for v in dataset.label_validations if v.provenance_valid)
    g4_ok = n_acc > 0 and n_prov_valid == n_acc
    record_gate(
        "G4",
        "Label Provenance & Scientific Review",
        g4_ok,
        f"provenance_valid={n_prov_valid}/{n_acc}"
        if g4_ok
        else f"label provenance incomplete or unreviewed (provenance_valid={n_prov_valid}, accepted={n_acc})",
    )

    # G5: Validated non-tied pairwise comparisons
    n_cmp = dataset.n_accepted_comparisons
    g5_ok = n_cmp > 0 and not dataset.blocking_issues
    record_gate(
        "G5",
        "Validated Non-Tied Pairwise Comparisons",
        g5_ok,
        f"accepted_comparisons={n_cmp} (ties_excluded={len(dataset.tie_comparisons)})"
        if g5_ok
        else (
            f"comparisons={n_cmp}; issues={list(dataset.blocking_issues)}"
            if dataset.blocking_issues
            else "zero validated non-tied pairwise comparisons"
        ),
    )

    # G6: Feature store completeness, non-PBL comparator & biological validation
    fs = dataset.feature_store
    g6_ok = (
        fs.training_ready
        and len(fs.provenance_issues) == 0
        and len(fs.complete_pairs) > 0
        and dataset.X_diff.shape[0] > 0
        and dataset.X_diff.shape[1] == len(FEATURE_ORDER)
    )
    record_gate(
        "G6",
        "Complete & Validated Indication Feature Store",
        g6_ok,
        f"complete_pairs={len(fs.complete_pairs)} sha256={fs.sha256 or 'in-memory'}"
        if g6_ok
        else "; ".join(fs.provenance_issues) or "feature store incomplete or training_ready=False",
    )

    # G7: Independence metadata & connected-component leakage audit
    missing_group_labels = [
        rec.label_id
        for rec in dataset.accepted_labels
        if not rec.patient_group_id or not rec.study_group_id
    ]
    n_comps = dataset.component_summary.n_components if dataset.component_summary else 0
    g7_ok = (
        not dataset.independence_report.issues
        and not missing_group_labels
        and n_comps >= max(2, min_components)
    )
    g7_detail = (
        f"connected_components={n_comps} axes={dataset.component_summary.axis_shared_edges}"
        if g7_ok and dataset.component_summary
        else (
            f"independence_issues={list(dataset.independence_report.issues)}; "
            f"missing_patient_or_study_group={missing_group_labels}; components={n_comps} (< {max(2, min_components)})"
        )
    )
    record_gate("G7", "Multi-Axis Independence Audit", g7_ok, g7_detail)

    # G8: Leakage-safe splits & pre-designated external holdout cohort
    g8_ok = False
    g8_detail = "insufficient components for split verification"
    if dataset.n_oriented_rows > 0 and n_comps >= max(2, n_cv_splits):
        try:
            if require_external_cohort:
                if not external_component_ids:
                    raise ValueError("external_component_ids is required when require_external_cohort=True")
                plan = connected_component_train_val_test_split(
                    dataset.leakage_records,
                    dataset.y,
                    val_size=0.0,
                    external_component_ids=external_component_ids,
                )
                g8_ok = plan.is_leakage_free and len(plan.train_components) >= max(2, n_cv_splits)
                g8_detail = (
                    f"external_components={len(plan.test_components)}, dev_components={len(plan.train_components)}"
                    if g8_ok
                    else f"development pool has {len(plan.train_components)} components (< {max(2, n_cv_splits)} required for CV)"
                )
            else:
                g8_ok = True
                g8_detail = f"internal connected-component splits verified ({n_comps} components)"
        except ValueError as exc:
            g8_detail = str(exc)
    elif require_external_cohort and not external_component_ids:
        g8_detail = "no independent external evaluation cohort (external_component_ids) designated"
    record_gate("G8", "Leakage-Safe Splits & External Holdout", g8_ok, g8_detail)

    # G9: Pipeline contract, hyperparameter suitability & hash reproducibility
    cfg = hyperparameters or XGBoostHyperparameters.small_sample_regularized()
    hp_warnings = cfg.check_sample_size_suitability(n_comps)
    warnings.extend(hp_warnings)
    g9_ok = list(fs.feature_order) == FEATURE_ORDER or fs.feature_order == tuple(FEATURE_ORDER)
    record_gate(
        "G9",
        "Pipeline Contract & Reproducibility",
        g9_ok,
        f"canonical 11 features verified, config preset={cfg.preset}, sha256_entries={len(dataset.sha256_manifest)}"
        if g9_ok
        else "canonical 11-feature order verification failed",
    )

    # G10: Scientific-owner authorization sign-off
    g10_ok = bool(scientific_owner_authorization and str(scientific_owner_authorization).strip())
    record_gate(
        "G10",
        "Scientific-Owner Training Authorization",
        g10_ok,
        f"authorization_ref={scientific_owner_authorization}"
        if g10_ok
        else "written scientific-owner sign-off required before fitting",
    )

    counts = {
        "total_labels": len(dataset.labels),
        "accepted_labels": n_acc,
        "positive_labels": n_pos,
        "negative_labels": n_neg,
        "inconclusive_labels": len(dataset.inconclusive_labels),
        "rejected_labels": len(dataset.rejected_labels),
        "tie_comparisons": len(dataset.tie_comparisons),
        "accepted_comparisons": n_cmp,
        "oriented_training_rows": dataset.n_oriented_rows,
        "connected_components": n_comps,
        "feature_store_complete_pairs": len(fs.complete_pairs),
        "feature_store_incomplete_pairs": len(fs.incomplete_pairs),
    }

    verdict = "READY" if not blockers else "BLOCKED"
    return TrainingReadinessReport(
        verdict=verdict,
        indication=dataset.indication,
        gates=tuple(gates),
        counts=counts,
        blockers=tuple(blockers),
        warnings=tuple(dict.fromkeys(warnings)),
    )


def evaluate_repository_readiness(root: str | Path = ".") -> dict[str, Any]:
    """Read-only live audit verifying actual BSPAI repository readiness across artifacts."""
    base = Path(root)
    blockers: list[str] = []

    proposal_path = base / "docs/target_universe/curated_label_proposal_v1.json"
    proposal = inspect_curated_label_proposal(proposal_path)
    if proposal["accepted_count"] == 0:
        blockers.append(
            f"G3/G4: curated_label_proposal_v1.json has 0/{proposal['candidate_count']} accepted labels "
            f"(pending_review={proposal['pending_review_count']}, rejected={proposal['rejected_count']}, "
            f"non_null_values={proposal['non_null_value_count']})"
        )
    if proposal["scientific_endpoint_registry"] == "NONE_APPROVED":
        blockers.append("G2: scientific_endpoint_registry = NONE_APPROVED")

    nsclc_pkg_path = base / "data/training/nsclc_v2_3"
    nsclc_pkg = inspect_versioned_training_package(nsclc_pkg_path)
    if nsclc_pkg["row_count"] == 0:
        blockers.append(
            f"G5: {nsclc_pkg_path.as_posix()}/pairwise_comparisons.csv has 0 rows "
            f"(empty_reason={nsclc_pkg['empty_reason']})"
        )

    bio_statuses = {
        "NSCLC": "NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING (Task 10D.84)",
        "HCC": "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING (Task 10D.76 / 10D.103)",
        "HNSCC": "PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE ONLY — HUMAN REVIEW PENDING (Task 10D.87 / 10D.109)",
        "PDAC": "OUT OF SCOPE FOR BIOLOGICAL VALIDATION (Task 10D.66)",
    }
    store_candidates = {
        "NSCLC": base / "data/features/nsclc_v2/nsclc_feature_store_v2.json",
        "HCC": base / "data/processed/hcc_v2/feature_store.json",
        "HNSCC": base / "data/precomputed_features_hnscc.json",
        "PDAC": base / "data/precomputed_features_pdac.json",
    }

    indication_stores: dict[str, Any] = {}
    for ind, store_path in store_candidates.items():
        if not store_path.is_file():
            indication_stores[ind] = {
                "path": store_path.as_posix(),
                "exists": False,
                "training_ready": False,
                "biological_validation_status": bio_statuses[ind],
                "provenance_issues": [f"feature store missing: {store_path.as_posix()}"],
            }
            blockers.append(f"G6 ({ind}): feature store absent at {store_path.as_posix()}")
            continue

        snap = load_feature_store(
            store_path,
            indication=ind,
            biological_validation_status=bio_statuses[ind],
        )
        indication_stores[ind] = {
            "path": snap.path,
            "exists": True,
            "sha256": snap.sha256,
            "version": snap.version,
            "complete_pairs": len(snap.complete_pairs),
            "incomplete_pairs": len(snap.incomplete_pairs),
            "training_ready": snap.training_ready,
            "feature_readiness": snap.feature_readiness,
            "training_readiness": snap.training_readiness,
            "biological_validation_status": bio_statuses[ind],
            "provenance_issues": list(snap.provenance_issues),
        }
        if not snap.training_ready:
            blockers.append(
                f"G6 ({ind}): {snap.provenance_issues[0] if snap.provenance_issues else 'training_ready=false'}"
            )

    models_dir = base / "models"
    model_artifacts = (
        sorted(p.name for p in models_dir.iterdir() if p.name != ".gitkeep")
        if models_dir.is_dir()
        else []
    )

    ind_rep = proposal["independence_report"]
    if ind_rep.warnings or ind_rep.issues:
        blockers.append(
            f"G7: independence audit flagged missing patient_group_id in "
            f"{proposal['missing_patient_group_id_count']}/{proposal['candidate_count']} records, "
            f"missing study_group_id in {proposal['missing_study_group_id_count']}/{proposal['candidate_count']}, "
            f"and {len(ind_rep.duplicate_pair_observations)} repeated (indication, pair) groups"
        )
    blockers.append("G8: zero external outcome-labeled evaluation cohorts staged in repository")
    blockers.append("G10: no scientific-owner authorization issued; serving gates fail closed (HTTP 503)")

    return {
        "verdict": "BLOCKED",
        "training_authorized": False,
        "trained_model_artifacts": model_artifacts,
        "curated_label_proposal": {
            "path": proposal["path"],
            "sha256": proposal["sha256"],
            "status": proposal["status"],
            "scientific_endpoint_registry": proposal["scientific_endpoint_registry"],
            "candidate_count": proposal["candidate_count"],
            "accepted_count": proposal["accepted_count"],
            "pending_review_count": proposal["pending_review_count"],
            "uncertain_count": proposal["uncertain_count"],
            "rejected_count": proposal["rejected_count"],
            "non_null_value_count": proposal["non_null_value_count"],
            "provenance_valid_count": proposal["provenance_valid_count"],
            "pairwise_eligible_count": proposal["pairwise_eligible_count"],
        },
        "nsclc_training_package": nsclc_pkg,
        "feature_stores": indication_stores,
        "blockers": blockers,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(evaluate_repository_readiness(), indent=2))
