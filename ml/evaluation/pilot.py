"""Indication-scoped, strict-feature pilot assembly and grouped evaluation.

This module's evaluator can fit models when explicitly called. The Task 7B
verification uses only assembly and fold-plan helpers; it does not call fit.

LEGACY ANALYSIS ONLY — NOT A TRAINING ENTRY POINT. This module still reads the
legacy ``stage_rank`` column for historical pilot reports. Task 10D.104/10D.116
training, readiness, splitting, and evaluation modules must never import it,
and ``stage_rank`` is prohibited as a training or evaluation target.
"""
from __future__ import annotations

# Marker used by tests to prove the legacy `stage_rank` path stays isolated.
LEGACY_STAGE_RANK_TARGET = True

import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.data.pairwise import build_pairwise, canonical_pair_id, group_split, validate_feature_matrix


def load_clinical_eligible(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("eligible_training") == "yes"]
    for row in rows:
        row["pair"] = canonical_pair_id(row["target1"], row["target2"])
        row["stage_rank"] = int(row["stage_rank"])
    return rows


def load_store(path: str) -> dict:
    """Load an existing store; missing stores (notably PDAC) remain unavailable."""
    if not Path(path).is_file():
        return {}
    with open(path, encoding="utf-8") as f:
        store = json.load(f)
    out = {}
    for row in store.get("rows", []):
        out[canonical_pair_id(row["target1"], row["target2"])] = row
    return out


# indication_scope -> (tumor key, store path, feature-space tag)
SCOPE_STORES = {
    "in-scope:NSCLC": ("NSCLC", "data/precomputed_features_nsclc.json", "NSCLC"),
    "in-scope:pancreatic": ("PDAC", "data/precomputed_features_pdac.json", "PDAC"),
    "in-scope:HNSCC": ("HNSCC", "data/precomputed_features_hnscc.json", "HNSCC"),
    "in-scope:liver-HCC": ("HCC", "data/precomputed_features_hcc.json", "HCC"),
}


def _feature_values(store_row: dict) -> tuple[list, list[str]]:
    features = store_row.get("features")
    if not isinstance(features, dict):
        features = {}
    missing = [name for name in FEATURE_ORDER if name not in features]
    invalid = []
    values = []
    for name in FEATURE_ORDER:
        if name not in features:
            values.append(None)
            continue
        value = features[name]
        if isinstance(value, bool):
            invalid.append(name)
            values.append(value)
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            invalid.append(name)
            values.append(value)
            continue
        if not math.isfinite(number):
            invalid.append(name)
        values.append(number)
    return values, sorted(set(missing + invalid + list(store_row.get("missing_features") or [])))


def _canonical_feature_values(features: list[float], store_target_pair: tuple, pair: str) -> list[float]:
    """Align order-sensitive activity features to alphabetical canonical targets."""
    canonical_targets = tuple(pair.split("__"))
    original_targets = tuple(str(value).strip().upper() for value in store_target_pair)
    if len(original_targets) != 2 or set(original_targets) != set(canonical_targets):
        raise ValueError(
            f"feature-store target pair {store_target_pair!r} does not match canonical pair {pair}"
        )
    if original_targets == canonical_targets:
        return list(features)
    ordered = list(features)
    activity_1 = FEATURE_ORDER.index("target_activity_1")
    activity_2 = FEATURE_ORDER.index("target_activity_2")
    ordered[activity_1], ordered[activity_2] = ordered[activity_2], ordered[activity_1]
    return ordered


def _clinical_source_id(row: dict) -> str | None:
    """Return a source identifier present in the clinical record, if available."""
    for name in ("trial_id", "clinical_trial_id", "nct_id"):
        value = str(row.get(name) or "").strip()
        if value:
            return value
    haystack = " ".join(str(row.get(name) or "") for name in ("indication", "status", "inclusion_rationale"))
    match = re.search(r"\bNCT\d{8}\b", haystack, flags=re.IGNORECASE)
    if match:
        return match.group(0).upper()
    source_url = str(row.get("source_url") or "").strip()
    return source_url or None


def assemble(rows: list[dict], stores: dict[str, dict]) -> dict:
    """Attach features by canonical target pair while preserving program evidence.

    Records with the same pair and the same explicit rank share one pair group;
    records with conflicting ranks stay visible but are not used to generate
    pairwise comparisons until their outcome policy is reviewed.
    """
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        pair = row.get("pair") or canonical_pair_id(row["target1"], row["target2"])
        pair = canonical_pair_id(*pair.split("__"))
        scope = row.get("indication_scope") or row.get("indication")
        key = (pair, str(scope))
        grouped[key].append({**row, "pair": pair, "indication_scope": str(scope)})

    reps: dict[tuple[str, str], dict] = {}
    label_conflicts: list[dict] = []
    for key, programs in grouped.items():
        ranks = sorted({int(program["stage_rank"]) for program in programs})
        record = {
            **programs[0],
            "clinical_programs": programs,
            "program_count": len(programs),
            "label_status": "consistent" if len(ranks) == 1 else "conflicting",
            "training_eligible": len(ranks) == 1,
            "source_record_ids": [_clinical_source_id(program) for program in programs],
        }
        # A consistent group can use its shared rank. For conflicting labels,
        # retain a nullable representative rank for reporting only.
        record["stage_rank"] = ranks[0] if len(ranks) == 1 else None
        reps[key] = record
        if len(ranks) > 1:
            label_conflicts.append({
                "pair": key[0], "indication_scope": key[1], "ranks": ranks,
                "clinical_programs": programs,
                "reason": "conflicting clinical program ranks; excluded from pairwise comparisons",
            })

    attached, incomplete = [], []
    by_indication: dict[str, list[dict]] = defaultdict(list)
    for (pair, scope), row in reps.items():
        store_config = SCOPE_STORES.get(scope)
        if store_config is None:
            incomplete.append({**row, "reason": "indication_feature_store_unavailable", "missing_features": list(FEATURE_ORDER)})
            continue
        tumor, store_path, space = store_config
        store_row = stores.get(store_path, {}).get(pair)
        if store_row is None:
            incomplete.append({**row, "reason": "feature_store_unavailable", "missing_features": list(FEATURE_ORDER), "provenance": None})
            continue
        features, missing = _feature_values(store_row)
        provenance = store_row.get("provenance")
        if missing:
            incomplete.append({
                **row, "reason": "features_incomplete", "missing_features": missing,
                "feature_values": dict(zip(FEATURE_ORDER, features)),
                "provenance": provenance,
            })
            continue
        # Validate without coercive imputation and retain store provenance/metadata.
        store_target_pair = (store_row.get("target1"), store_row.get("target2"))
        vector = validate_feature_matrix(
            [_canonical_feature_values(features, store_target_pair, pair)],
            pair_ids=[pair], indications=[tumor], feature_names=FEATURE_ORDER
        )[0]
        clinical_target_pair = (row.get("target1"), row.get("target2"))
        attached_row = {
            **row, "features": vector.tolist(), "feature_names": list(FEATURE_ORDER),
            "space": space, "indication": tumor,
            "clinical_programs": row["clinical_programs"],
            "clinical_source_record_ids": row["source_record_ids"],
            "clinical_target_pair_original": clinical_target_pair,
            "missing_features": list(store_row.get("missing_features") or []),
            "provenance": provenance,
            "source_record_id": row["source_record_ids"],
            "original_target_pair": store_target_pair,
            "feature_target_pair_original": store_target_pair,
        }
        attached.append(attached_row)
        by_indication[tumor].append(attached_row)

    comparisons = []
    for indication, items in by_indication.items():
        comparable = [item for item in items if item.get("training_eligible", True)]
        if not comparable:
            continue
        built = build_pairwise(
            [item["features"] for item in comparable],
            [item["stage_rank"] for item in comparable],
            [item["pair"] for item in comparable],
            indications=[indication] * len(comparable),
            feature_names=FEATURE_ORDER,
            source_ids=[item.get("source_record_id") for item in comparable],
            target_pairs=[item.get("original_target_pair") for item in comparable],
        )
        comparisons.extend(built["comparisons"])
    return {"representatives": reps, "attached": attached, "incomplete": incomplete,
            "label_conflicts": label_conflicts,
            "comparisons": comparisons}


def grouped_evaluation_folds(attached: list[dict], n_splits: int = 4) -> list[dict]:
    """Construct indication-isolated folds; each canonical pair is held out once."""
    by_indication: dict[str, list[dict]] = defaultdict(list)
    for row in attached:
        if row.get("training_eligible", True):
            by_indication[row["indication"]].append(row)
    folds: list[dict] = []
    for indication, items in sorted(by_indication.items()):
        pair_ids = [row["pair"] for row in items]
        if len(set(pair_ids)) < n_splits:
            folds.append({"indication": indication, "fold": None, "status": "not_estimable",
                          "reason": (f"requested {n_splits} folds but indication has "
                                     f"only {len(set(pair_ids))} canonical target pairs"),
                          "train_rows": [], "test_rows": [], "train_pair_ids": [],
                          "test_pair_ids": [], "test_comparisons": [],
                          "n_test_comparisons": 0})
            continue
        splits = group_split(pair_ids, n_splits=n_splits)
        for fold_number, (train_idx, test_idx) in enumerate(splits):
            train_rows = [items[i] for i in train_idx]
            test_rows = [items[i] for i in test_idx]
            train_pairs = {row["pair"] for row in train_rows}
            test_pairs = {row["pair"] for row in test_rows}
            if train_pairs & test_pairs:
                raise RuntimeError("canonical target-pair leakage across evaluation fold")
            test_data = build_pairwise(
                [row["features"] for row in test_rows], [row["stage_rank"] for row in test_rows],
                [row["pair"] for row in test_rows], indications=[indication] * len(test_rows),
                feature_names=FEATURE_ORDER,
                source_ids=[row.get("source_record_id") for row in test_rows],
                target_pairs=[row.get("original_target_pair") for row in test_rows],
            )
            folds.append({"indication": indication, "fold": fold_number,
                          "train_rows": train_rows, "test_rows": test_rows,
                          "train_pair_ids": sorted(train_pairs), "test_pair_ids": sorted(test_pairs),
                          "test_comparisons": test_data["comparisons"],
                          "n_test_comparisons": test_data["n_pairs"]})
    comparison_ids = [c["comparison_id"] for fold in folds for c in fold["test_comparisons"]]
    if len(comparison_ids) != len(set(comparison_ids)):
        raise RuntimeError("duplicate/mirrored held-out comparison counted across folds")
    return folds


def run_grouped_evaluation(attached: list[dict], n_splits: int = 4, seed: int = 42) -> dict:
    """Fit and score an exploratory grouped pairwise evaluator when explicitly invoked."""
    import numpy as np
    from ml.config import seed_everything
    from ml.data.pairwise import build_pairwise
    from ml.training.train_xgboost import make_model

    folds = grouped_evaluation_folds(attached, n_splits=n_splits)
    results = []
    for fold in folds:
        if fold.get("status") == "not_estimable":
            results.append({"indication": fold["indication"], "fold": None,
                            "status": "not_estimable", "reason": fold["reason"],
                            "n_test_comparisons": 0})
            continue
        indication = fold["indication"]
        train_rows, test_rows = fold["train_rows"], fold["test_rows"]
        train = build_pairwise(
            [row["features"] for row in train_rows], [row["stage_rank"] for row in train_rows],
            [row["pair"] for row in train_rows], indications=[indication] * len(train_rows),
            feature_names=FEATURE_ORDER,
            source_ids=[row.get("source_record_id") for row in train_rows],
            target_pairs=[row.get("original_target_pair") for row in train_rows],
        )
        if train["n_pairs"] == 0 or len(set(train["y"].tolist())) < 2:
            results.append({"indication": indication, "fold": fold["fold"], "status": "not_estimable",
                            "reason": "training fold has no valid two-class pairwise comparisons",
                            "n_test_comparisons": fold["n_test_comparisons"]})
            continue
        seed_everything(seed)
        model = make_model({"random_state": seed})
        model.fit(train["X_diff"], train["y"])
        scores = []
        for comparison in fold["test_comparisons"]:
            by_pair = {row["pair"]: row for row in test_rows}
            left, right = by_pair[comparison["pair1_id"]], by_pair[comparison["pair2_id"]]
            prediction = int(model.predict((np.asarray(left["features"]) - np.asarray(right["features"])).reshape(1, -1))[0])
            actual = int(left["stage_rank"] < right["stage_rank"])
            scores.append(float(prediction == actual))
        results.append({"indication": indication, "fold": fold["fold"], "status": "scored",
                        "n_test_comparisons": len(scores),
                        "concordance": float(np.mean(scores)) if scores else None})
    scored = [result for result in results if result["status"] == "scored" and result["concordance"] is not None]
    return {"results": results, "n_heldout_comparisons": sum(r["n_test_comparisons"] for r in results),
            "mean_fold_concordance": float(np.mean([r["concordance"] for r in scored])) if scored else None,
            "status": "exploratory_only" if scored else "not_estimable"}


def main() -> dict:
    rows = load_clinical_eligible("docs/target_universe/clinical_four_indication_draft_v3.csv")
    stores = {path: load_store(path) for _, path, _ in SCOPE_STORES.values()}
    assembled = assemble(rows, stores)
    fold_plan = grouped_evaluation_folds(assembled["attached"], n_splits=4)
    historical = json.loads(Path("docs/pilot_v3_lopo.json").read_text(encoding="utf-8"))
    indication_stats: dict[str, dict] = {}
    for scope, (tumor, _, _) in SCOPE_STORES.items():
        scope_rows = [row for row in rows if row.get("indication_scope") == scope]
        scope_reps = [row for (_, row_scope), row in assembled["representatives"].items()
                      if row_scope == scope]
        scope_incomplete = [row for row in assembled["incomplete"]
                            if row.get("indication_scope") == scope]
        missing_counts: dict[str, int] = {}
        for row in scope_incomplete:
            for name in row.get("missing_features", []):
                missing_counts[name] = missing_counts.get(name, 0) + 1
        attached = [row for row in assembled["attached"] if row["indication"] == tumor]
        comparisons = [row for row in assembled["comparisons"]
                       if row.get("indication") == tumor]
        pair_count = len({row["pair"] for row in attached if row.get("training_eligible", True)})
        if not attached:
            fold_feasibility = {
                "status": "not_estimable",
                "reason": "no complete feature attachments",
                "n_splits_requested": 4,
                "n_pair_groups": 0,
            }
        elif pair_count < 4:
            fold_feasibility = {
                "status": "not_estimable",
                "reason": f"4 folds requested but only {pair_count} canonical pair groups are attached",
                "n_splits_requested": 4,
                "n_pair_groups": pair_count,
            }
        else:
            fold_feasibility = {
                "status": "feasible_for_fold_plan_only",
                "reason": None,
                "n_splits_requested": 4,
                "n_pair_groups": pair_count,
            }
        indication_stats[tumor] = {
            "eligible_label_rows": len(scope_rows),
            "representative_target_pairs": len(scope_reps),
            "complete_feature_attachments": len(attached),
            "incomplete_feature_attachments": len(scope_incomplete),
            "conflicting_label_pairs": sum(
                1 for item in assembled["label_conflicts"]
                if item["indication_scope"] == scope
            ),
            "missing_features_by_indication": missing_counts,
            "valid_unequal_rank_comparisons": len(comparisons),
            "grouped_fold_feasibility": fold_feasibility,
        }

    return {
        "report_type": "current_assembly_only",
        "assembly_status": "complete_only_feature_attachment",
        "eligible_rows": len(rows), "representative_rows": len(assembled["representatives"]),
        "attached_rows": len(assembled["attached"]),
        "complete_feature_attachments": len(assembled["attached"]),
        "incomplete_feature_attachments": len(assembled["incomplete"]),
        "missing_features_by_indication": {
            indication: data["missing_features_by_indication"]
            for indication, data in indication_stats.items()
        },
        "indications": indication_stats,
        "incomplete_rows": [{"pair": row["pair"], "scope": row["indication_scope"],
                             "reason": row["reason"], "missing_features": row.get("missing_features", [])}
                            for row in assembled["incomplete"]],
        "valid_comparisons": len(assembled["comparisons"]),
        "label_conflicts": assembled["label_conflicts"],
        "grouped_fold_plan": [{"indication": fold["indication"], "fold": fold["fold"],
                               "status": fold.get("status", "ready"),
                               "n_test_comparisons": fold["n_test_comparisons"],
                               "reason": fold.get("reason")}
                              for fold in fold_plan],
        "heldout_comparisons_in_estimable_folds": sum(
            fold["n_test_comparisons"] for fold in fold_plan
            if fold.get("status") != "not_estimable"),
        "evaluation": {
            "status": "not_performed",
            "model_fitted": False,
            "metrics_calculated": False,
            "reason": "this command assembles current labels/features and fold feasibility only",
        },
        "historical_evaluation": {
            "source_report": "docs/pilot_v3_lopo.json",
            "report_origin_commit": "bf64b67",
            "evaluator_source_commit": "44a5c56",
            "status": "historical_record_not_reproduced",
            "recorded_metrics": historical.get("lopo", {}).get("summary", {}),
            "metrics_are_current": False,
            "reproduction_status": "not_run; reproducing requires model fitting",
        },
        "verdict": "assembly statistics only; no current model performance result",
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
