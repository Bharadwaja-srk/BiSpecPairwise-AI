"""Task 10D.119 HCC patient coverage and exclusion provenance snapshot.

The HCC v2 feature store already carries per-pair patient coverage and exclusion
metadata. This script does not change the store or any feature value; it lifts
that metadata into a versioned, auditable provenance artifact and a flat CSV.

Outputs:
    data/processed/hcc_v2/patient_coverage_provenance_v1_1.json
    data/processed/hcc_v2/patient_coverage_by_pair.csv
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

from ml.data.feature_contract import sha256_file


ROOT = Path(".")
STORE = ROOT / "data/processed/hcc_v2/feature_store.json"
CROSSWALK = ROOT / "data/processed/hcc_v2/sample_patient_crosswalk.csv"
OUT_JSON = ROOT / "data/processed/hcc_v2/patient_coverage_provenance_v1_1.json"
OUT_CSV = ROOT / "data/processed/hcc_v2/patient_coverage_by_pair.csv"

PROVENANCE_FIELDS = (
    "dataset",
    "matrix",
    "generator",
    "normalization",
    "tumor_selector",
    "safety_reference_selector",
    "population_column",
    "selected_clusters",
    "selected_lineages",
    "patient_group_column",
    "patients_contributing",
    "patient_count",
    "patient_count_expected",
    "patients_with_feature_values",
    "patients_excluded_for_population_coverage",
    "safety_reference_patients",
    "safety_reference_patient_count",
    "patient_aggregation",
    "threshold",
    "cells_used_tumor",
    "pathway_source",
    "embedding_source",
    "safety_reference",
)


def _crosswalk_summary() -> dict[str, Any]:
    with CROSSWALK.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_patient: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        by_patient.setdefault(str(row["patientno"]).strip(), []).append(row)
    tumor_patients = sorted(
        patient
        for patient, samples in by_patient.items()
        if any(sample["NormalvsTumor"] == "T" for sample in samples)
    )
    reference_patients = sorted(
        patient
        for patient, samples in by_patient.items()
        if all(sample["NormalvsTumor"] == "N" for sample in samples)
    )
    return {
        "path": CROSSWALK.as_posix(),
        "sha256": sha256_file(CROSSWALK),
        "specimen_rows": len(rows),
        "patient_column": "patientno",
        "patient_count": len(by_patient),
        "patient_ids": sorted(by_patient),
        "tumor_patients": tumor_patients,
        "tumor_patient_count": len(tumor_patients),
        "reference_only_patients": reference_patients,
        "reference_only_patient_count": len(reference_patients),
        "normal_vs_tumor_counts": dict(Counter(row["NormalvsTumor"] for row in rows)),
        "specimens_per_patient": {patient: len(samples) for patient, samples in sorted(by_patient.items())},
    }


def main() -> int:
    store = json.loads(STORE.read_text(encoding="utf-8"))
    crosswalk = _crosswalk_summary()

    pairs: list[dict[str, Any]] = []
    all_excluded: set[str] = set()
    all_contributing: set[str] = set()
    for row in store.get("rows") or ():
        provenance = row.get("provenance") or {}
        pair_id = "__".join(sorted((str(row["target1"]).upper(), str(row["target2"]).upper())))
        record: dict[str, Any] = {
            "pair_id": pair_id,
            "target1": row.get("target1"),
            "target2": row.get("target2"),
            "feature_status": row.get("feature_status"),
            "readiness_status": row.get("readiness_status"),
            "missing_features": list(row.get("missing_features") or ()),
            "provenance_values_recorded_unchanged": {
                field: provenance.get(field) for field in PROVENANCE_FIELDS
            },
        }
        pairs.append(record)
        all_excluded.update(provenance.get("patients_excluded_for_population_coverage") or ())
        all_contributing.update(provenance.get("patients_contributing") or ())

    artifact = {
        "artifact_version": "hcc_v2_patient_coverage_provenance/1.1",
        "created_date": "2026-12-07",
        "task": "10D.119",
        "source_feature_store": {
            "path": STORE.as_posix(),
            "sha256": sha256_file(STORE),
            "version": store.get("version"),
            "dataset": store.get("dataset"),
            "tumor": store.get("tumor"),
        },
        "source_crosswalk": crosswalk,
        "values_unchanged": True,
        "feature_values_modified": False,
        "feature_order_modified": False,
        "readiness_flags_modified": False,
        "note": (
            "Metadata-only provenance snapshot. Every per-pair patient coverage and exclusion "
            "value is copied from the existing HCC v2 feature store. No feature value, feature "
            "order, readiness flag, or biological classification was changed or imputed."
        ),
        "crosswalk_summary": crosswalk,
        "coverage_summary": {
            "pair_count": len(pairs),
            "complete_pairs": sum(1 for p in pairs if p["feature_status"] == "complete"),
            "incomplete_pairs": sum(1 for p in pairs if p["feature_status"] != "complete"),
            "union_patients_contributing": sorted(all_contributing),
            "union_patient_count": len(all_contributing),
            "union_patients_excluded_for_population_coverage": sorted(all_excluded),
            "union_excluded_count": len(all_excluded),
        },
        "global_blockers": {
            "clinical_labels_attached": store.get("clinical_labels_attached"),
            "feature_readiness": store.get("feature_readiness"),
            "training_readiness": store.get("training_readiness"),
        },
        "pairs": pairs,
    }

    OUT_JSON.write_text(json.dumps(artifact, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    with OUT_CSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "pair_id",
                "target1",
                "target2",
                "feature_status",
                "readiness_status",
                "missing_features",
                "patient_count",
                "patient_count_expected",
                "patients_contributing",
                "patients_with_feature_values",
                "patients_excluded_for_population_coverage",
                "safety_reference_patients",
                "safety_reference_patient_count",
                "cells_used_tumor",
                "safety_reference",
            ],
        )
        writer.writeheader()
        for pair in pairs:
            values = pair["provenance_values_recorded_unchanged"]
            writer.writerow(
                {
                    "pair_id": pair["pair_id"],
                    "target1": pair["target1"],
                    "target2": pair["target2"],
                    "feature_status": pair["feature_status"],
                    "readiness_status": pair["readiness_status"],
                    "missing_features": "; ".join(pair["missing_features"]),
                    "patient_count": values.get("patient_count"),
                    "patient_count_expected": values.get("patient_count_expected"),
                    "patients_contributing": "; ".join(values.get("patients_contributing") or ()),
                    "patients_with_feature_values": "; ".join(
                        values.get("patients_with_feature_values") or ()
                    ),
                    "patients_excluded_for_population_coverage": "; ".join(
                        values.get("patients_excluded_for_population_coverage") or ()
                    ),
                    "safety_reference_patients": "; ".join(
                        values.get("safety_reference_patients") or ()
                    ),
                    "safety_reference_patient_count": values.get("safety_reference_patient_count"),
                    "cells_used_tumor": values.get("cells_used_tumor"),
                    "safety_reference": values.get("safety_reference"),
                }
            )

    print(f"wrote {OUT_JSON.as_posix()} ({len(pairs)} pairs)")
    print(f"wrote {OUT_CSV.as_posix()}")
    print(f"store sha256: {sha256_file(STORE)}")
    print(f"crosswalk: {crosswalk['specimen_rows']} specimens, {crosswalk['patient_count']} patients")
    print(f"tumor patients: {crosswalk['tumor_patients']}")
    print(f"complete pairs: {artifact['coverage_summary']['complete_pairs']}/{len(pairs)}")
    print(
        "union exclusions:",
        artifact["coverage_summary"]["union_patients_excluded_for_population_coverage"],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
