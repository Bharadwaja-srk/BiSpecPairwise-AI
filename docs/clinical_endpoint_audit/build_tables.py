"""Rebuild the reviewed candidate and eligible tables from the evidence ledger."""
import csv
import json
from pathlib import Path

from app.services.target_store import resolve_feature_record

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIELDS = ["study", "arms", "indication", "pair_left", "pair_right", "endpoint",
          "time_frame", "analyzed_n_left", "analyzed_n_right", "effect", "confidence_interval",
          "source", "disposition", "features_left", "features_right", "v2_ready_both"]

def main():
    path = ROOT / "data/features/nsclc_v2/nsclc_feature_store_v2.json"
    store = json.loads(path.read_text())
    ready = {tuple(sorted((r["target1"], r["target2"]))) for r in store["rows"] if r["training_ready"]}
    with (HERE / "evidence.csv").open() as source:
        records = list(csv.DictReader(source))
    keys = set()
    for row in records:
        pairs = []
        for side in ("left", "right"):
            pair = tuple(sorted(row["pair_" + side].split("__")))
            pairs.append(pair)
            record = resolve_feature_record(*pair, indication=row["indication"])
            row["features_" + side] = record["feature_status"]
        key = (row["study"], row["arms"], tuple(sorted(pairs)))
        if key in keys:
            raise ValueError(f"Duplicate comparison: {key}")
        keys.add(key)
        row["v2_ready_both"] = row["indication"] == "NSCLC" and all(p in ready for p in pairs)
    # This dated audit contains only excluded comparisons. New evidence needs adjudication.
    if any(r["disposition"] != "no_verified_comparative_effect" for r in records):
        raise ValueError("Unexpected evidence disposition. Review eligibility before exporting.")
    for name, rows in [("feature_join.csv", records), ("eligible_training.csv", [])]:
        with (HERE / name).open("w", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

if __name__ == "__main__":
    main()
