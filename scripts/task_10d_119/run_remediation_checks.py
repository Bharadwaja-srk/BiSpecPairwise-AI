"""Task 10D.119 metadata-remediation verification.

Re-runs the canonical 11-feature contract, the HCC coverage-provenance snapshot
comparison, and the multi-axis connected-component leakage audit against the
remediated v2 label proposal. Read-only with respect to labels, features, and
models.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.data.feature_contract import load_feature_store
from ml.data.pairwise_loader import inspect_curated_label_proposal
from ml.evaluation.splitting import (
    LeakageEntityRecord,
    assign_connected_components,
    connected_component_train_val_test_split,
)
from ml.training.readiness import evaluate_repository_readiness


ROOT = Path(".")
V2 = ROOT / "docs/target_universe/curated_label_proposal_v2.json"
OUT = ROOT / "docs/task_10d_119_metadata_remediation_checks.json"

BIO_STATUS = {
    "NSCLC": "NOT BIOLOGICALLY VALIDATED — LOCAL EVIDENCE INSUFFICIENT — HUMAN REVIEW PENDING (Task 10D.84)",
    "HCC": "PARTIALLY BIOLOGICALLY SUPPORTED — HUMAN REVIEW PENDING (Task 10D.76 / 10D.103)",
    "HNSCC": "PARTIALLY BIOLOGICALLY SUPPORTED — BROAD-LINEAGE ONLY — HUMAN REVIEW PENDING (Task 10D.87 / 10D.109)",
    "PDAC": "OUT OF SCOPE FOR BIOLOGICAL VALIDATION (Task 10D.66)",
}

STORES = {
    "NSCLC": ROOT / "data/features/nsclc_v2/nsclc_feature_store_v2.json",
    "HCC": ROOT / "data/processed/hcc_v2/feature_store.json",
    "HNSCC": ROOT / "data/precomputed_features_hnscc.json",
    "PDAC": ROOT / "data/precomputed_features_pdac.json",
}

HCC_PROVENANCE = ROOT / "data/processed/hcc_v2/patient_coverage_provenance_v1_1.json"


def _feature_contract_checks() -> dict[str, Any]:
    results: dict[str, Any] = {}
    for indication, path in STORES.items():
        if not path.is_file():
            results[indication] = {
                "path": path.as_posix(),
                "exists": False,
                "canonical_feature_order": False,
                "complete_pairs": 0,
                "incomplete_pairs": 0,
                "finite_complete_vectors": 0,
                "training_ready": False,
                "provenance_issues": [f"feature store missing: {path.as_posix()}"],
            }
            continue
        snap = load_feature_store(
            path, indication=indication, biological_validation_status=BIO_STATUS[indication]
        )
        finite = 0
        for pair_id, vector in snap.complete_vectors.items():
            if vector is not None and len(vector) == len(FEATURE_ORDER) and np.isfinite(vector).all():
                finite += 1
        results[indication] = {
            "path": snap.path,
            "sha256": snap.sha256,
            "exists": True,
            "version": snap.version,
            "canonical_feature_order": list(snap.feature_order) == list(FEATURE_ORDER),
            "declared_feature_order": list(snap.feature_order),
            "complete_pairs": len(snap.complete_pairs),
            "incomplete_pairs": len(snap.incomplete_pairs),
            "complete_pair_ids": list(snap.complete_pairs),
            "incomplete_pair_ids": list(snap.incomplete_pairs),
            "finite_complete_vectors": finite,
            "training_ready": snap.training_ready,
            "feature_readiness": snap.feature_readiness,
            "training_readiness": snap.training_readiness,
            "provenance_issues": list(snap.provenance_issues),
        }
    return results


def _hcc_provenance_check() -> dict[str, Any]:
    if not HCC_PROVENANCE.is_file():
        return {"exists": False, "values_match_store": False, "issue": "coverage provenance artifact missing"}
    artifact = json.loads(HCC_PROVENANCE.read_text(encoding="utf-8"))
    store = json.loads(STORES["HCC"].read_text(encoding="utf-8"))
    store_by_pair = {
        "__".join(sorted((str(row["target1"]).upper(), str(row["target2"]).upper()))): row
        for row in store.get("rows") or ()
    }
    mismatches: list[str] = []
    for pair in artifact.get("pairs") or ():
        pair_id = pair["pair_id"]
        store_row = store_by_pair.get(pair_id)
        if store_row is None:
            mismatches.append(f"pair missing from store: {pair_id}")
            continue
        stored = pair.get("provenance_values_recorded_unchanged") or {}
        source = store_row.get("provenance") or {}
        for field in (
            "patient_count",
            "patient_count_expected",
            "patients_contributing",
            "patients_with_feature_values",
            "patients_excluded_for_population_coverage",
            "safety_reference_patients",
            "safety_reference_patient_count",
            "cells_used_tumor",
        ):
            if stored.get(field) != source.get(field):
                mismatches.append(f"{pair_id}.{field}: artifact={stored.get(field)!r} store={source.get(field)!r}")
    return {
        "exists": True,
        "path": HCC_PROVENANCE.as_posix(),
        "artifact_version": artifact.get("artifact_version"),
        "pairs": len(artifact.get("pairs") or []),
        "values_match_store": not mismatches,
        "mismatches": mismatches,
        "values_unchanged": bool(artifact.get("values_unchanged")),
        "feature_values_modified": bool(artifact.get("feature_values_modified")),
    }


def _leakage_records(labels: list[dict[str, Any]]) -> list[LeakageEntityRecord]:
    records: list[LeakageEntityRecord] = []
    for idx, rec in enumerate(labels):
        meta = rec.get("source_metadata") or {}
        programs = tuple(
            str(meta[key]).strip()
            for key in ("program_id", "program", "drug")
            if isinstance(meta.get(key), str) and str(meta[key]).strip()
        )
        records.append(
            LeakageEntityRecord(
                row_index=idx,
                comparison_id=str(rec["label_id"]),
                target_pairs=(str(rec["target_pair"]),),
                program_ids=programs,
                patient_group_ids=(str(rec["patient_group_id"]),) if rec.get("patient_group_id") else (),
                study_group_ids=(str(rec["study_group_id"]),) if rec.get("study_group_id") else (),
                evidence_sources=(
                    str(rec.get("evidence_identifier") or rec.get("evidence_source") or "").strip(),
                )
                if (rec.get("evidence_identifier") or rec.get("evidence_source"))
                else (),
            )
        )
    return records


def _leakage_checks(payload: dict[str, Any]) -> dict[str, Any]:
    labels_by_indication: dict[str, list[dict[str, Any]]] = {}
    for item in payload["candidate_records"]:
        rec = item["label_record"]
        labels_by_indication.setdefault(rec["indication"], []).append(rec)

    results: dict[str, Any] = {}
    for indication, labels in sorted(labels_by_indication.items()):
        records = _leakage_records(labels)
        summary = assign_connected_components(records)
        split_result: dict[str, Any] = {"attempted": False}
        if summary.n_components >= 3:
            split_result["attempted"] = True
            try:
                plan = connected_component_train_val_test_split(
                    records, y=None, test_size=0.2, val_size=0.2
                )
                split_result.update(
                    {
                        "succeeded": True,
                        "leakage_free": plan.is_leakage_free,
                        "train_components": len(plan.train_components),
                        "val_components": len(plan.val_components),
                        "test_components": len(plan.test_components),
                        "leakage_issues": list(plan.leakage_issues),
                    }
                )
            except ValueError as exc:
                split_result.update({"succeeded": False, "error": str(exc)})
        else:
            split_result["error"] = (
                f"only {summary.n_components} connected components; at least 3 required "
                "for a train/validation/test split"
            )
        results[indication] = {
            "label_records": len(labels),
            "n_components": summary.n_components,
            "component_sizes": [len(v) for v in summary.component_to_indices.values()],
            "axis_shared_edges": summary.axis_shared_edges,
            "structural_split_probe": split_result,
            "labeled_training_rows": 0,
            "usable_for_training": False,
            "note": (
                "This is a grouping audit over candidate label records, not a training split. "
                "Zero accepted labels and zero comparisons mean no leakage-safe training partition "
                "can be formed; the structural probe only verifies that component grouping is "
                "internally consistent."
            ),
        }
    return results


def main() -> int:
    payload = json.loads(V2.read_text(encoding="utf-8"))
    feature = _feature_contract_checks()
    hcc = _hcc_provenance_check()
    leakage = _leakage_checks(payload)
    repository = evaluate_repository_readiness(ROOT)
    v2_inspection = inspect_curated_label_proposal(V2)

    comparison_rows = 0
    comparison_path = ROOT / "data/training/nsclc_v2_3/pairwise_comparisons.csv"
    if comparison_path.is_file():
        import csv

        with comparison_path.open(encoding="utf-8", newline="") as handle:
            comparison_rows = max(0, sum(1 for _ in csv.DictReader(handle)))

    models_dir = ROOT / "models"
    model_artifacts = (
        sorted(p.name for p in models_dir.iterdir() if p.name != ".gitkeep")
        if models_dir.is_dir()
        else []
    )

    comparison_split: dict[str, Any] = {"attempted": False}
    try:
        comparison_split["attempted"] = True
        connected_component_train_val_test_split([], y=None, test_size=0.2, val_size=0.2)
        comparison_split.update({"succeeded": True, "usable_for_training": True})
    except ValueError as exc:
        comparison_split.update(
            {"succeeded": False, "error": str(exc), "usable_for_training": False}
        )

    checks = {
        "task": "10D.119",
        "check_date": "2026-12-07",
        "proposal": {
            "path": V2.as_posix(),
            "sha256": v2_inspection["sha256"],
            "status": v2_inspection["status"],
            "scientific_endpoint_registry": v2_inspection["scientific_endpoint_registry"],
            "candidate_count": v2_inspection["candidate_count"],
            "accepted_count": v2_inspection["accepted_count"],
            "pending_review_count": v2_inspection["pending_review_count"],
            "rejected_count": v2_inspection["rejected_count"],
            "non_null_value_count": v2_inspection["non_null_value_count"],
            "provenance_valid_count": v2_inspection["provenance_valid_count"],
            "pairwise_eligible_count": v2_inspection["pairwise_eligible_count"],
            "missing_patient_group_id_count": v2_inspection["missing_patient_group_id_count"],
            "missing_study_group_id_count": v2_inspection["missing_study_group_id_count"],
        },
        "feature_contract": feature,
        "hcc_coverage_provenance": hcc,
        "leakage_safety": leakage,
        "training_data": {
            "pairwise_comparison_rows": comparison_rows,
            "comparison_split_probe": comparison_split,
            "trained_model_artifacts": model_artifacts,
            "training_authorized": repository.get("training_authorized"),
            "repository_verdict": repository.get("verdict"),
        },
        "repository_readiness_baseline_v1": {
            "verdict": repository.get("verdict"),
            "training_authorized": repository.get("training_authorized"),
            "blockers": repository.get("blockers", []),
        },
        "summary": {
            "feature_contract_canonical_all_present_stores": all(
                item.get("canonical_feature_order") for item in feature.values() if item.get("exists")
            ),
            "hcc_coverage_provenance_unchanged": hcc.get("values_match_store"),
            "accepted_labels": v2_inspection["accepted_count"],
            "pairwise_eligible_labels": v2_inspection["pairwise_eligible_count"],
            "comparison_rows": comparison_rows,
            "comparison_split_usable": comparison_split.get("usable_for_training"),
            "training_performed": bool(model_artifacts),
        },
    }

    OUT.write_text(json.dumps(checks, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"wrote {OUT.as_posix()}")
    print("feature contract:")
    for indication, item in feature.items():
        print(
            f"  {indication:5s} exists={item.get('exists')} canonical={item.get('canonical_feature_order')} "
            f"complete={item.get('complete_pairs')} incomplete={item.get('incomplete_pairs')} "
            f"finite={item.get('finite_complete_vectors')} training_ready={item.get('training_ready')}"
        )
    print(f"HCC coverage provenance unchanged: {hcc.get('values_match_store')} (mismatches={len(hcc.get('mismatches', []))})")
    for indication, item in leakage.items():
        print(
            f"leakage {indication:5s}: labels={item['label_records']} components={item['n_components']} "
            f"structural_probe={item['structural_split_probe'].get('succeeded')} "
            f"usable_for_training={item['usable_for_training']}"
        )
    print(f"comparison split probe: {comparison_split}")
    print(f"v2: records={v2_inspection['candidate_count']} accepted={v2_inspection['accepted_count']} "
          f"pending={v2_inspection['pending_review_count']} rejected={v2_inspection['rejected_count']} "
          f"provenance_valid={v2_inspection['provenance_valid_count']} eligible={v2_inspection['pairwise_eligible_count']}")
    print(f"comparisons={comparison_rows} models={model_artifacts} repository={repository.get('verdict')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
