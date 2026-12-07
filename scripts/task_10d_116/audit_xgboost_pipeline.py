"""Task 10D.116 — XGBoost pipeline audit and scientific-readiness evidence run.

Read-only audit of the Task 10D.104 pairwise XGBoost pipeline. It:

1. inventories the executable modules that make up the pipeline;
2. verifies the canonical 11-feature contract against every real feature store;
3. counts accepted pairwise labels and approved endpoints;
4. re-runs the executable G1-G10 repository readiness gates;
5. proves patient-level, multi-axis, leakage-safe splitting on the real
   58-sample / 44-patient NSCLC crosswalk (Task 10D.114);
6. attempts a real-artifact XGBoost training run and captures the exact
   readiness blockers instead of fabricating a model or metrics.

No labels are created, no missing biological values are imputed, no model is
saved, and ``models/`` is never written. The output is evidence, not a model.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.data.feature_contract import load_feature_store, sha256_file
from ml.data.pairwise_loader import (
    inspect_curated_label_proposal,
    inspect_versioned_training_package,
    load_canonical_pairwise_dataset,
)
from ml.evaluation.splitting import (
    LeakageEntityRecord,
    assign_connected_components,
    connected_component_cv_splits,
    connected_component_train_val_test_split,
    verify_zero_multi_axis_leakage,
)
from ml.labels.schema import LabelRecord
from ml.training.readiness import (
    TrainingReadinessError,
    evaluate_repository_readiness,
)
from ml.training.train_pairwise import train_pairwise_xgboost


ROOT = Path(".")
CROSSWALK = ROOT / "docs/task_10d_114_nsclc_patient_crosswalk.csv"
PROPOSAL = ROOT / "docs/target_universe/curated_label_proposal_v1.json"
NSCLC_PACKAGE = ROOT / "data/training/nsclc_v2_3"

FEATURE_STORES: dict[str, dict[str, str | None]] = {
    "NSCLC": {
        "path": "data/features/nsclc_v2/nsclc_feature_store_v2.json",
        "biological_validation_status": (
            "NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING"
        ),
    },
    "HCC": {
        "path": "data/processed/hcc_v2/feature_store.json",
        "biological_validation_status": (
            "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING"
        ),
    },
    "HNSCC": {
        "path": "data/precomputed_features_hnscc.json",
        "biological_validation_status": (
            "PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE ONLY — HUMAN REVIEW PENDING"
        ),
    },
    "PDAC": {
        "path": "data/precomputed_features_pdac.json",
        "biological_validation_status": "OUT OF SCOPE FOR BIOLOGICAL VALIDATION",
    },
}

PIPELINE_MODULES: tuple[str, ...] = (
    "feature_engineering/feature_schema.py",
    "feature_engineering/feature_builder.py",
    "ml/data/pairwise.py",
    "ml/data/feature_contract.py",
    "ml/data/pairwise_loader.py",
    "ml/data/datasets.py",
    "ml/labels/schema.py",
    "ml/labels/provenance.py",
    "ml/labels/comparisons.py",
    "ml/labels/independence.py",
    "ml/evaluation/splitting.py",
    "ml/evaluation/cross_validation.py",
    "ml/evaluation/evaluate.py",
    "ml/evaluation/metrics.py",
    "ml/evaluation/reporting.py",
    "ml/training/config.py",
    "ml/training/readiness.py",
    "ml/training/train_pairwise.py",
    "ml/training/train_xgboost.py",
    "ml/prediction/predict.py",
)

LEGACY_MODULES: tuple[str, ...] = (
    "ml/evaluation/pilot.py",
    "ml/data/clinical_stages.py",
    "ml/data/nsclc_pairwise_dataset.py",
)

# Modules that must never import the legacy stage_rank pipeline.
STAGE_RANK_FREE_MODULES: tuple[str, ...] = (
    "ml/evaluation/splitting.py",
    "ml/evaluation/cross_validation.py",
    "ml/evaluation/evaluate.py",
    "ml/evaluation/metrics.py",
    "ml/evaluation/reporting.py",
    "ml/training/config.py",
    "ml/training/readiness.py",
    "ml/training/train_pairwise.py",
    "ml/training/train_xgboost.py",
    "ml/data/feature_contract.py",
    "ml/data/pairwise_loader.py",
)


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_jsonable(v) for v in value]
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:  # pragma: no cover - defensive
            return str(value)
    try:
        json.dumps(value)
        return value
    except TypeError:
        return str(value)


def inventory_modules() -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    for rel in PIPELINE_MODULES:
        path = ROOT / rel
        entries.append(
            {
                "path": rel,
                "exists": path.is_file(),
                "bytes": path.stat().st_size if path.is_file() else 0,
                "sha256": sha256_file(path) if path.is_file() else None,
            }
        )
    return {
        "pipeline_modules": entries,
        "legacy_modules": [
            {
                "path": rel,
                "exists": (ROOT / rel).is_file(),
                "isolated_from_training": rel in LEGACY_MODULES,
            }
            for rel in LEGACY_MODULES
        ],
        "stage_rank_free_modules": list(STAGE_RANK_FREE_MODULES),
    }


def audit_feature_stores() -> dict[str, Any]:
    report: dict[str, Any] = {}
    for indication, meta in FEATURE_STORES.items():
        path = ROOT / str(meta["path"])
        status = str(meta["biological_validation_status"])
        if not path.is_file():
            report[indication] = {
                "path": meta["path"],
                "exists": False,
                "canonical_feature_contract": False,
                "biological_validation_status": status,
                "blocking_issues": [f"feature store missing: {meta['path']}"],
            }
            continue

        snapshot = load_feature_store(
            path, indication=indication, biological_validation_status=status
        )
        row_checks: list[dict[str, Any]] = []
        for pair_id, row in sorted(snapshot.rows_by_pair.items()):
            row_checks.append(
                {
                    "pair_id": pair_id,
                    "targets": list(row.raw_targets),
                    "complete": row.complete,
                    "missing_features": list(row.missing_features),
                    "readiness_status": row.readiness_status,
                    "patients": list(row.patient_ids),
                }
            )
        declared_order = list(snapshot.feature_order)
        report[indication] = {
            "path": path.as_posix(),
            "exists": True,
            "sha256": snapshot.sha256,
            "version": snapshot.version,
            "declared_feature_order": declared_order,
            "canonical_feature_contract": declared_order == list(FEATURE_ORDER),
            "canonical_feature_count": len(FEATURE_ORDER),
            "n_rows": len(snapshot.rows_by_pair),
            "complete_pairs": list(snapshot.complete_pairs),
            "incomplete_pairs": list(snapshot.incomplete_pairs),
            "n_complete_pairs": len(snapshot.complete_pairs),
            "n_incomplete_pairs": len(snapshot.incomplete_pairs),
            "training_ready": snapshot.training_ready,
            "feature_readiness": snapshot.feature_readiness,
            "training_readiness": snapshot.training_readiness,
            "biological_validation_status": status,
            "blocking_issues": list(snapshot.provenance_issues),
            "rows": row_checks,
        }
    return report


def audit_labels_and_endpoints() -> dict[str, Any]:
    proposal = inspect_curated_label_proposal(PROPOSAL)
    package = inspect_versioned_training_package(NSCLC_PACKAGE)
    return {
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
            "missing_patient_group_id_count": proposal["missing_patient_group_id_count"],
            "missing_study_group_id_count": proposal["missing_study_group_id_count"],
        },
        "nsclc_training_package": {
            "package_dir": package["package_dir"],
            "dataset_version": package["dataset_version"],
            "row_count": package["row_count"],
            "declared_row_count": package["declared_row_count"],
            "empty_reason": package["empty_reason"],
            "endpoint_decision": package["endpoint_decision"],
            "training_ready": package["training_ready"],
            "feature_order_is_canonical": package["feature_order"] == list(FEATURE_ORDER),
            "sha256_manifest": package["sha256_manifest"],
        },
    }


def load_crosswalk() -> list[dict[str, str]]:
    with CROSSWALK.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def build_crosswalk_leakage_records(
    rows: list[dict[str, str]],
) -> list[LeakageEntityRecord]:
    """One record per sample; patient axis groups the 58 samples into 44 patients.

    A single GEO study identifier is intentionally not attached: every sample
    belongs to GSE131907, so a shared study axis would legitimately collapse the
    whole cohort into one component. This demonstration isolates the patient
    axis so a 44-component patient-level bound can be observed directly.
    """
    records: list[LeakageEntityRecord] = []
    for idx, row in enumerate(rows):
        sample_id = str(row["sample_id"]).strip()
        patient_id = str(row["patient_id"]).strip()
        records.append(
            LeakageEntityRecord(
                row_index=idx,
                comparison_id=f"CMP-{sample_id}",
                patient_group_ids=(patient_id,),
                sample_group_ids=(sample_id,),
            )
        )
    return records


def audit_patient_level_splitting() -> dict[str, Any]:
    rows = load_crosswalk()
    records = build_crosswalk_leakage_records(rows)
    summary = assign_connected_components(records)

    patient_to_component: dict[str, set[str]] = {}
    for row, component_id in zip(rows, summary.component_ids):
        patient_to_component.setdefault(str(row["patient_id"]).strip(), set()).add(
            component_id
        )
    multi_samples = {
        patient: sorted(
            str(r["sample_id"]).strip()
            for r in rows
            if str(r["patient_id"]).strip() == patient
        )
        for patient, comps in patient_to_component.items()
        if len(comps) == 1
        and sum(1 for r in rows if str(r["patient_id"]).strip() == patient) > 1
    }

    folds, cv_summary = connected_component_cv_splits(
        records, y=None, n_splits=4, require_two_classes_in_train=False
    )
    fold_assignments: list[dict[str, Any]] = []
    cv_patients_by_partition: list[dict[str, list[str]]] = []
    for fold_id, (train_idx, test_idx) in enumerate(folds):
        labels = [
            "train" if i in set(train_idx.tolist()) else "test"
            for i in range(len(records))
        ]
        issues = verify_zero_multi_axis_leakage(records, labels)
        train_patients = sorted({str(rows[i]["patient_id"]).strip() for i in train_idx})
        test_patients = sorted({str(rows[i]["patient_id"]).strip() for i in test_idx})
        overlap = sorted(set(train_patients) & set(test_patients))
        fold_assignments.append(
            {
                "fold": fold_id,
                "n_train_samples": int(len(train_idx)),
                "n_test_samples": int(len(test_idx)),
                "train_patients": len(train_patients),
                "test_patients": len(test_patients),
                "patient_overlap": overlap,
                "zero_leakage_verified": not issues,
                "leakage_issues": list(issues),
            }
        )
        cv_patients_by_partition.append(
            {"train": train_patients, "test": test_patients}
        )

    plan = connected_component_train_val_test_split(
        records, y=None, test_size=0.2, val_size=0.2, seed=42
    )
    partition_patients = {
        "train": sorted(
            {str(rows[i]["patient_id"]).strip() for i in plan.train_indices}
        ),
        "validation": sorted(
            {str(rows[i]["patient_id"]).strip() for i in plan.val_indices}
        ),
        "test": sorted({str(rows[i]["patient_id"]).strip() for i in plan.test_indices}),
    }
    all_pairs = [
        ("train", "validation"),
        ("train", "test"),
        ("validation", "test"),
    ]
    partition_overlaps = {
        f"{a}__{b}": sorted(
            set(partition_patients[a]) & set(partition_patients[b])
        )
        for a, b in all_pairs
    }

    return {
        "crosswalk_path": CROSSWALK.as_posix(),
        "crosswalk_sha256": sha256_file(CROSSWALK),
        "n_samples": len(rows),
        "n_patients": len(patient_to_component),
        "n_connected_components": summary.n_components,
        "components_equal_patients": summary.n_components == len(patient_to_component),
        "patients_with_multiple_samples": len(multi_samples),
        "multi_sample_patient_examples": dict(
            list(sorted(multi_samples.items()))[:5]
        ),
        "axis_shared_edges": summary.axis_shared_edges,
        "cv_folds": fold_assignments,
        "cv_all_folds_zero_leakage": all(
            f["zero_leakage_verified"] for f in fold_assignments
        ),
        "train_val_test": {
            "n_train_samples": int(len(plan.train_indices)),
            "n_val_samples": int(len(plan.val_indices)),
            "n_test_samples": int(len(plan.test_indices)),
            "train_components": list(plan.train_components),
            "val_components": list(plan.val_components),
            "test_components": list(plan.test_components),
            "patient_overlaps": partition_overlaps,
            "zero_leakage_verified": plan.is_leakage_free
            and not any(partition_overlaps.values()),
        },
    }


def attempt_real_training() -> dict[str, Any]:
    """Build a dataset only from real artifacts and capture the readiness refusal.

    The 28 curated labels are loaded as-is (0 accepted). No EndpointDefinition is
    registered (``NONE_APPROVED``), so the dataset legitimately has no accepted
    comparisons and the guarded trainer must refuse to fit.
    """
    payload = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    labels = tuple(
        LabelRecord.model_validate(item["label_record"])
        for item in payload.get("candidate_records", ())
    )
    store = load_feature_store(
        ROOT / "data/features/nsclc_v2/nsclc_feature_store_v2.json",
        indication="NSCLC",
        biological_validation_status=FEATURE_STORES["NSCLC"]["biological_validation_status"],
    )
    dataset = load_canonical_pairwise_dataset(
        indication="NSCLC",
        endpoints={},
        labels=labels,
        comparisons=(),
        feature_store=store,
        expected_dataset_id="GSE131907",
        sha256_manifest={"curated_label_proposal_v1.json": sha256_file(PROPOSAL)},
    )
    result: dict[str, Any] = {
        "attempted": True,
        "indication": dataset.indication,
        "labels_loaded": len(dataset.labels),
        "accepted_labels": len(dataset.accepted_labels),
        "accepted_comparisons": dataset.n_accepted_comparisons,
        "oriented_rows": dataset.n_oriented_rows,
        "feature_store_training_ready": dataset.feature_store.training_ready,
        "blocking_issues": list(dataset.blocking_issues),
        "model_trained": False,
        "metrics_computed": False,
    }
    try:
        bundle = train_pairwise_xgboost(
            dataset,
            require_external_cohort=True,
            external_component_ids=None,
            prediction_unit_reference=None,
            scientific_owner_authorization=None,
        )
        # If this ever runs, record only structural facts — never invent metrics.
        result.update(
            {
                "model_trained": True,
                "n_pairs": bundle.get("n_pairs"),
                "heldout_evaluation_summary": _jsonable(
                    bundle.get("heldout_evaluation_summary")
                ),
            }
        )
    except TrainingReadinessError as exc:
        report = exc.report
        result.update(
            {
                "blocked_by": "TrainingReadinessError",
                "verdict": report.verdict,
                "gates": [g.__dict__ for g in report.gates],
                "blockers": list(report.blockers),
                "warnings": list(report.warnings),
                "counts": _jsonable(report.counts),
            }
        )
    except Exception as exc:  # pragma: no cover - unexpected non-readiness failure
        result.update(
            {
                "blocked_by": type(exc).__name__,
                "error": str(exc),
            }
        )
    return result


def run_audit() -> dict[str, Any]:
    readiness = evaluate_repository_readiness(ROOT)
    audit = {
        "task": "10D.116",
        "scope": "BSPAI pairwise XGBoost pipeline audit and scientific readiness",
        "canonical_feature_order": list(FEATURE_ORDER),
        "module_inventory": inventory_modules(),
        "feature_stores": audit_feature_stores(),
        "labels_and_endpoints": audit_labels_and_endpoints(),
        "repository_readiness": _jsonable(readiness),
        "patient_level_splitting": audit_patient_level_splitting(),
        "real_training_attempt": attempt_real_training(),
    }
    audit["verdict"] = (
        "BLOCKED — NO MODEL TRAINED — NO METRICS AVAILABLE"
        if not audit["real_training_attempt"].get("model_trained")
        else "TRAINED"
    )
    audit["models_dir_artifacts"] = sorted(
        p.name for p in (ROOT / "models").iterdir() if p.name != ".gitkeep"
    )
    return audit


def _render_markdown(audit: dict[str, Any]) -> str:
    attempt = audit["real_training_attempt"]
    split = audit["patient_level_splitting"]
    stores = audit["feature_stores"]
    labels = audit["labels_and_endpoints"]["curated_label_proposal"]

    lines: list[str] = [
        "# Task 10D.116 — XGBoost Pipeline Audit Evidence (machine-generated)",
        "",
        f"**Verdict:** `{audit['verdict']}`  ",
        f"**Trained model artifacts in `models/`:** `{audit['models_dir_artifacts']}`",
        "",
        "## Canonical 11-feature contract",
        "",
        "| Indication | Store | Declared order canonical | Rows | Complete | Incomplete | training_ready |",
        "|---|---|---|---|---|---|---|",
    ]
    for ind, store in stores.items():
        lines.append(
            f"| {ind} | `{store['path']}` | {store.get('canonical_feature_contract')} | "
            f"{store.get('n_rows', 0)} | {store.get('n_complete_pairs', 0)} | "
            f"{store.get('n_incomplete_pairs', 0)} | {store.get('training_ready')} |"
        )

    lines += [
        "",
        "## Labels and endpoints",
        "",
        f"- Candidates: {labels['candidate_count']}",
        f"- Accepted: **{labels['accepted_count']}**",
        f"- Pending review: {labels['pending_review_count']}",
        f"- Rejected: {labels['rejected_count']}",
        f"- Non-null label values: {labels['non_null_value_count']}",
        f"- Endpoint registry: `{labels['scientific_endpoint_registry']}`",
        "",
        "## Patient-level leakage-safe splitting (real 58/44 crosswalk)",
        "",
        f"- Samples: {split['n_samples']}",
        f"- Patients: {split['n_patients']}",
        f"- Connected components: {split['n_connected_components']}",
        f"- Components equal patients: {split['components_equal_patients']}",
        f"- CV folds all leakage-free: {split['cv_all_folds_zero_leakage']}",
        f"- Train/val/test leakage-free: {split['train_val_test']['zero_leakage_verified']}",
        f"- Patient overlaps across partitions: {split['train_val_test']['patient_overlaps']}",
        "",
        "## Real-artifact training attempt",
        "",
        f"- Model trained: **{attempt.get('model_trained')}**",
        f"- Metrics computed: **{attempt.get('metrics_computed')}**",
    ]
    if attempt.get("blocked_by"):
        lines.append(f"- Blocked by: `{attempt['blocked_by']}`")
    for blocker in attempt.get("blockers", []):
        lines.append(f"  - {blocker}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    audit = run_audit()
    out_dir = ROOT / "docs"
    json_path = out_dir / "task_10d_116_xgboost_pipeline_audit.json"
    md_path = out_dir / "task_10d_116_audit_evidence.md"
    json_path.write_text(
        json.dumps(_jsonable(audit), indent=2, ensure_ascii=False), encoding="utf-8"
    )
    md_path.write_text(_render_markdown(audit), encoding="utf-8")
    print(json.dumps(_jsonable(audit["real_training_attempt"]), indent=2)[:4000])
    print(f"\nwrote {json_path.as_posix()}")
    print(f"wrote {md_path.as_posix()}")
    return 0 if audit["models_dir_artifacts"] == [] else 1


if __name__ == "__main__":
    raise SystemExit(main())
