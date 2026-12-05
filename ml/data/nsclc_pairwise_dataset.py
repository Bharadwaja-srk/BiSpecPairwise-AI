"""Build a provenance-preserving NSCLC clinical evidence package.

This module deliberately emits no training labels when the clinical endpoint
has not been approved. It never alters the input clinical table or feature
store and refuses to overwrite an existing versioned output directory.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any


CLINICAL_INPUT = Path("docs/target_universe/clinical_four_indication_draft_v3.csv")
FEATURE_INPUT = Path("data/features/nsclc_v2/nsclc_feature_store_v2.json")
OUTPUT_DIR = Path("data/training/nsclc_v2_3")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_pair(target1: str, target2: str) -> str:
    """Canonicalize a two-target identity, rejecting incomplete/self pairs."""
    a, b = str(target1 or "").strip().upper(), str(target2 or "").strip().upper()
    if not a or not b:
        raise ValueError("both target symbols are required")
    if a == b:
        raise ValueError(f"self-pair is invalid: {a}")
    return "__".join(sorted((a, b)))


def _program_id(row: dict[str, str]) -> str:
    identity = "\x1f".join(
        (row.get("drug", ""), row.get("indication", ""), row.get("source_url", ""))
    )
    return "NSCLC-PROG-" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:12]


def _phase_text(stage: str) -> str:
    text = str(stage or "").strip()
    if re.search(r"\bapproved\b", text, re.IGNORECASE):
        return "approved"
    match = re.search(
        r"phase\s*(?:[IVX]+[a-z]?|\d+[a-z]?)(?:\s*/\s*(?:[IVX]+[a-z]?|\d+[a-z]?))?",
        text,
        re.IGNORECASE,
    )
    return match.group(0) if match else "unresolved"


def _source_confidence(row: dict[str, str]) -> str:
    quality = row.get("verification_status", "").strip().lower()
    if quality.startswith("verified-fda"):
        return "high_for_regulatory_claim_only"
    if "review-only" in quality or "pr-only" in quality:
        return "low_independent_verification_missing"
    if "peer-reviewed" in quality:
        return "moderate_peer_review_or_registry_source; efficacy_not_harmonized"
    if "registry" in quality:
        return "moderate_for_registered_design_only; sponsor_submitted_record"
    return "low_or_unclassified_source_quality"


def _source_conflict(row: dict[str, str]) -> str:
    drug = row.get("drug", "").lower()
    rank = row.get("stage_rank", "").strip()
    if drug.startswith("ivonescimab"):
        return "overall China approval and NSCLC indication Phase 3 are separate scopes; verify the regulatory record and cutoff"
    if drug.startswith("volrustomig") or drug.startswith("bintrafusp"):
        return f"legacy stage_rank={rank} mixes disposition/outcome with phase; retain phase attained and disposition separately"
    if drug.startswith("tobemstomig"):
        return "source row uses tobemstomig and sabestomig names; confirm alias and program identity"
    if drug.startswith("opamtistomig"):
        return "company-PR-only phase/status lacks independent source verification in the curated record"
    if drug.startswith("cibisatamab"):
        return "source row does not establish NSCLC-specific program population/eligibility"
    if drug.startswith("ibi363"):
        return "review-only sourcing and out-of-universe IL2 format; registry source required for program adjudication"
    return "no additional conflict recorded in the source table; clinical endpoint remains unharmonized"


def build_artifacts(
    clinical_path: Path = CLINICAL_INPUT,
    feature_path: Path = FEATURE_INPUT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    """Write a typed evidence/mapping package and an explicitly empty dataset."""
    if output_dir.exists():
        raise FileExistsError(f"refusing to overwrite versioned output: {output_dir}")
    with clinical_path.open(encoding="utf-8-sig", newline="") as handle:
        clinical = [row for row in csv.DictReader(handle) if "NSCLC" in row.get("indication", "")]
    feature_store = json.loads(feature_path.read_text(encoding="utf-8"))
    feature_rows = feature_store.get("rows", [])
    feature_order = feature_store.get("feature_order", [])
    if len(feature_order) != 11 or not feature_rows:
        raise ValueError("feature store failed the expected schema/non-empty validation")

    by_pair: dict[str, list[dict[str, Any]]] = {}
    for index, row in enumerate(feature_rows):
        pair = canonical_pair(row.get("target1"), row.get("target2"))
        by_pair.setdefault(pair, []).append({"feature_row_id": f"NSCLC-FEAT-{index+1:03d}", **row})

    evidence, mapping, exclusions = [], [], []
    seen_programs: set[str] = set()
    attached_pairs: set[str] = set()
    for row in clinical:
        program_id = _program_id(row)
        if program_id in seen_programs:
            raise ValueError(f"duplicate clinical program identity: {program_id}")
        seen_programs.add(program_id)
        pair = canonical_pair(row.get("target1", ""), row.get("target2", ""))
        matches = by_pair.get(pair, [])
        if len(matches) > 1:
            raise ValueError(f"duplicate feature rows for canonical pair: {pair}")
        feature = matches[0] if matches else None
        if feature:
            attached_pairs.add(pair)
        eligible = row.get("eligible_training", "").strip().lower() == "yes"
        phase = _phase_text(row.get("indication_stage", ""))
        source_row = {
            **row,
            "program_id": program_id,
            "clinical_trial_ids": ";".join(sorted(set(re.findall(r"NCT\d{8}", " ".join(row.values()), re.I)))),
            "canonical_target_pair": pair,
            "phase_attained_extracted": phase,
            "program_disposition_source_text": row.get("status", ""),
            "efficacy_evidence_status": "not_harmonized_from_source_table",
            "ordinal_endpoint_label": "",
            "binary_endpoint_label": "",
            "source_evidence_url": row.get("source_url", ""),
            "source_quality_as_curated": row.get("verification_status", ""),
            "source_confidence_assessment": _source_confidence(row),
            "unresolved_source_conflict": _source_conflict(row),
            "endpoint_review": "not_comparable_for_pairwise_labeling",
        }
        evidence.append(source_row)
        map_row = {
            "program_id": program_id,
            "drug": row.get("drug", ""),
            "clinical_trial_ids": source_row["clinical_trial_ids"],
            "clinical_indication": row.get("indication", ""),
            "source_target1": row.get("target1", ""),
            "source_target2": row.get("target2", ""),
            "canonical_target_pair": pair,
            "feature_row_id": feature["feature_row_id"] if feature else "",
            "feature_target1": feature.get("target1", "") if feature else "",
            "feature_target2": feature.get("target2", "") if feature else "",
            "match_type": "exact_canonical_symbol_pair" if feature else "no_exact_feature_pair",
            "source_eligible_training_flag": row.get("eligible_training", ""),
            "endpoint_label": "",
            "attachment_status": "feature_attached_endpoint_unresolved" if feature and eligible else (
                "feature_attached_source_ineligible" if feature else "feature_missing_source_ineligible_or_unmatched"
            ),
        }
        mapping.append(map_row)
        if not eligible:
            exclusions.append({
                "program_id": program_id,
                "drug": row.get("drug", ""),
                "canonical_target_pair": pair,
                "source_eligibility": row.get("eligible_training", ""),
                "exclusion_reason": row.get("inclusion_rationale", "source table marks ineligible"),
                "endpoint_exclusion": "source excluded from eligible set; no clinical label assigned",
                "source_url": row.get("source_url", ""),
            })
        else:
            exclusions.append({
                "program_id": program_id,
                "drug": row.get("drug", ""),
                "canonical_target_pair": pair,
                "source_eligibility": row.get("eligible_training", ""),
                "exclusion_reason": "No approved common clinical endpoint; program phase/status are not efficacy labels and programs sharing a pair are not independent pair examples.",
                "endpoint_exclusion": "excluded from pairwise training comparisons",
                "source_url": row.get("source_url", ""),
            })

    output_dir.mkdir(parents=True)
    _write_csv(output_dir / "clinical_program_evidence.csv", evidence)
    _write_csv(output_dir / "feature_program_mapping.csv", mapping)
    comparison_columns = [
        "comparison_id", "endpoint_id", "target_pair_1", "target_pair_2", "program_id_1", "program_id_2",
        "label", "comparison_direction", "feature_row_id_1", "feature_row_id_2", "group_id",
        "source_url_1", "source_url_2", "exclusion_reason",
        *[f"feature_delta_{name}" for name in feature_order],
    ]
    _write_csv(output_dir / "pairwise_comparisons.csv", [], comparison_columns)
    _write_csv(output_dir / "program_exclusions.csv", exclusions)

    endpoint = {
        "decision": "NO_DEFENSIBLE_PAIRWISE_ENDPOINT",
        "phase_maturity": {
            "interpretation": "program development maturity at a fixed cutoff, not clinical efficacy",
            "status": "descriptive_program_level_only",
            "limitation": "current feature unit is target pair; multiple distinct programs share pairs, so phase cannot be attached to each pair without losing program identity or creating pseudo-replication",
        },
        "disposition": {
            "interpretation": "recruitment/termination/discontinuation status",
            "status": "not_an_ordinal_label",
            "limitation": "termination may reflect futility, portfolio decisions, or other causes; disposition must not be converted to a lower phase or assumed efficacy outcome",
        },
        "efficacy": {
            "status": "not_harmonized",
            "missing_dimensions": ["comparator", "endpoint definition", "population and line", "timepoint/follow-up", "regimen attribution", "results source/verification"],
        },
        "binary_success": "unsupported: no common prespecified success criterion and outcomes are not consistently available",
        "pairwise_comparison_count": 0,
        "reason": "no labels assigned; evidence is retained at program level without manufacturing target-pair rankings",
    }
    (output_dir / "endpoint_assessment.json").write_text(json.dumps(endpoint, indent=2) + "\n", encoding="utf-8")

    counts = {
        "program_records": len(evidence),
        "source_marked_eligible_program_records": sum(r.get("eligible_training", "").lower() == "yes" for r in clinical),
        "source_marked_ineligible_program_records": sum(r.get("eligible_training", "").lower() != "yes" for r in clinical),
        "distinct_clinical_target_pairs": len({canonical_pair(r["target1"], r["target2"]) for r in clinical}),
        "source_eligible_target_pair_groups": len({canonical_pair(r["target1"], r["target2"]) for r in clinical if r.get("eligible_training", "").lower() == "yes"}),
        "exact_feature_pair_groups": len(attached_pairs),
        "programs_with_exact_feature_attachment": sum(bool(r["feature_row_id"]) for r in mapping),
        "valid_unequal_label_comparisons": 0,
        "independent_comparison_groups": 0,
        "grouped_folds_feasible": False,
        "grouped_fold_reason": "zero labeled comparisons; eight attached target-pair groups cannot compensate for the absent validated endpoint",
    }
    schema = {
        "dataset_version": "nsclc_pairwise_training/2.2.0",
        "comparison_artifact": "pairwise_comparisons.csv",
        "columns": {
            **{name: "string" for name in comparison_columns if not name.startswith("feature_delta_") and name != "label"},
            "label": "int8",
            **{f"feature_delta_{name}": "float64" for name in feature_order},
        },
        "row_count": 0,
        "empty_reason": "NO_DEFENSIBLE_PAIRWISE_ENDPOINT",
        "counts": counts,
        "feature_order": feature_order,
        "feature_store_version": feature_store.get("version"),
        "training_ready": False,
    }
    (output_dir / "dataset_schema.json").write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
    reproducibility = {
        "dataset_version": "nsclc_pairwise_training/2.2.0",
        "build_module": "ml/data/nsclc_pairwise_dataset.py",
        "clinical_source_path": clinical_path.as_posix(),
        "clinical_source_sha256": sha256(clinical_path),
        "feature_store_path": feature_path.as_posix(),
        "feature_store_sha256": sha256(feature_path),
        "feature_store_declared_version": feature_store.get("version"),
        "endpoint_policy": "No phase/status-to-efficacy conversion; no label while endpoint is unapproved.",
        "overwrite_policy": "refuse if output directory exists",
        "counts": counts,
    }
    (output_dir / "reproducibility.json").write_text(json.dumps(reproducibility, indent=2) + "\n", encoding="utf-8")
    return counts


def _write_csv(path: Path, rows: list[dict[str, Any]], headers: list[str] | None = None) -> None:
    names = headers or (list(rows[0]) if rows else [])
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=names, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clinical", type=Path, default=CLINICAL_INPUT)
    parser.add_argument("--features", type=Path, default=FEATURE_INPUT)
    parser.add_argument("--outdir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    print(json.dumps(build_artifacts(args.clinical, args.features, args.outdir), indent=2))


if __name__ == "__main__":
    main()
