"""Indication-scoped, strict-feature pilot assembly and grouped evaluation.

This module's evaluator can fit models when explicitly called. The Task 7B
verification uses only assembly and fold-plan helpers; it does not call fit.
"""
from __future__ import annotations

import csv
import json
import math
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


def assemble(rows: list[dict], stores: dict[str, dict]) -> dict:
    """Select one representative per indication/pair and attach only complete matching features."""
    reps: dict[tuple[str, str], dict] = {}
    for row in rows:
        pair = row.get("pair") or canonical_pair_id(row["target1"], row["target2"])
        pair = canonical_pair_id(*pair.split("__"))
        scope = row.get("indication_scope") or row.get("indication")
        key = (pair, str(scope))
        if key not in reps or int(row["stage_rank"]) < int(reps[key]["stage_rank"]):
            reps[key] = {**row, "pair": pair, "indication_scope": str(scope)}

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
        vector = validate_feature_matrix(
            [features], pair_ids=[pair], indications=[tumor], feature_names=FEATURE_ORDER
        )[0]
        attached_row = {
            **row, "features": vector.tolist(), "feature_names": list(FEATURE_ORDER),
            "space": space, "indication": tumor,
            "missing_features": list(store_row.get("missing_features") or []),
            "provenance": provenance,
            "source_record_id": store_row.get("source_record_id") or store_row.get("source_id"),
            "original_target_pair": (store_row.get("target1"), store_row.get("target2")),
        }
        attached.append(attached_row)
        by_indication[tumor].append(attached_row)

    comparisons = []
    for indication, items in by_indication.items():
        built = build_pairwise(
            [item["features"] for item in items],
            [item["stage_rank"] for item in items],
            [item["pair"] for item in items],
            indications=[indication] * len(items),
            feature_names=FEATURE_ORDER,
            source_ids=[item.get("source_record_id") for item in items],
            target_pairs=[item.get("original_target_pair") for item in items],
        )
        comparisons.extend(built["comparisons"])
    return {"representatives": reps, "attached": attached, "incomplete": incomplete,
            "comparisons": comparisons}


def grouped_evaluation_folds(attached: list[dict], n_splits: int = 4) -> list[dict]:
    """Construct indication-isolated folds; each canonical pair is held out once."""
    by_indication: dict[str, list[dict]] = defaultdict(list)
    for row in attached:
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
    return {
        "eligible_rows": len(rows), "representative_rows": len(assembled["representatives"]),
        "attached_rows": len(assembled["attached"]),
        "incomplete_rows": [{"pair": row["pair"], "scope": row["indication_scope"],
                             "reason": row["reason"], "missing_features": row.get("missing_features", [])}
                            for row in assembled["incomplete"]],
        "valid_comparisons": len(assembled["comparisons"]),
        "grouped_fold_plan": [{"indication": fold["indication"], "fold": fold["fold"],
                               "status": fold.get("status", "ready"),
                               "n_test_comparisons": fold["n_test_comparisons"],
                               "reason": fold.get("reason")}
                              for fold in fold_plan],
        "heldout_comparisons_in_estimable_folds": sum(
            fold["n_test_comparisons"] for fold in fold_plan
            if fold.get("status") != "not_estimable"),
        "evaluation": "not run; Task 7B prohibits model fitting",
        "verdict": "exploratory counts only; no model performance claim",
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
