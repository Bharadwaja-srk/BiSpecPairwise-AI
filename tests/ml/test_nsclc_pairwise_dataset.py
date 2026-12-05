import csv
import json

import pytest

from ml.data.nsclc_pairwise_dataset import build_artifacts, canonical_pair


CLINICAL_FIELDS = [
    "drug", "target1", "target2", "indication", "indication_scope", "drug_overall_stage",
    "indication_stage", "stage_rank", "status", "evidence_date", "source_url",
    "verification_status", "eligible_training", "inclusion_rationale",
]


def _inputs(tmp_path, clinical_rows=None, feature_rows=None):
    clinical = tmp_path / "clinical.csv"
    feature = tmp_path / "features.json"
    clinical_rows = clinical_rows or [{
        "drug": "Candidate A", "target1": "B", "target2": "A",
        "indication": "NSCLC example NCT01234567", "indication_scope": "in-scope:NSCLC",
        "drug_overall_stage": "Investigational", "indication_stage": "Phase 3 discontinued",
        "stage_rank": "4", "status": "discontinued, reason pending", "evidence_date": "2026-01",
        "source_url": "https://example.org/trial", "verification_status": "registry",
        "eligible_training": "yes", "inclusion_rationale": "in scope",
    }]
    with clinical.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CLINICAL_FIELDS)
        writer.writeheader()
        writer.writerows(clinical_rows)
    feature_rows = feature_rows or [{"target1": "A", "target2": "B", "tumor": "NSCLC"}]
    feature.write_text(json.dumps({
        "version": "nsclc_feature_store/2.0.0",
        "feature_order": [f"f{i}" for i in range(11)],
        "rows": feature_rows,
    }), encoding="utf-8")
    return clinical, feature


def test_canonical_pair_is_order_independent_and_strict():
    assert canonical_pair("b", " A ") == "A__B"
    with pytest.raises(ValueError, match="self-pair"):
        canonical_pair("A", "a")
    with pytest.raises(ValueError, match="required"):
        canonical_pair("", "B")


def test_exact_pair_attachment_preserves_phase_and_disposition_without_label(tmp_path):
    clinical, features = _inputs(tmp_path)
    out = tmp_path / "out"
    counts = build_artifacts(clinical, features, out)
    with (out / "feature_program_mapping.csv").open(encoding="utf-8", newline="") as handle:
        mapping = next(csv.DictReader(handle))
    with (out / "clinical_program_evidence.csv").open(encoding="utf-8", newline="") as handle:
        evidence = next(csv.DictReader(handle))
    assert mapping["canonical_target_pair"] == "A__B"
    assert mapping["match_type"] == "exact_canonical_symbol_pair"
    assert evidence["phase_attained_extracted"] == "Phase 3"
    assert evidence["program_disposition_source_text"].startswith("discontinued")
    assert evidence["ordinal_endpoint_label"] == evidence["binary_endpoint_label"] == ""
    assert evidence["clinical_trial_ids"] == "NCT01234567"
    assert counts["program_records"] == 1


def test_unmatched_pairs_do_not_use_approximate_string_match(tmp_path):
    clinical, features = _inputs(tmp_path, clinical_rows=[{
        "drug": "Candidate A", "target1": "A1", "target2": "B", "indication": "NSCLC",
        "eligible_training": "yes", "source_url": "https://example.org/a",
    }])
    out = tmp_path / "out"
    build_artifacts(clinical, features, out)
    with (out / "feature_program_mapping.csv").open(encoding="utf-8", newline="") as handle:
        mapping = next(csv.DictReader(handle))
    assert mapping["feature_row_id"] == ""
    assert mapping["match_type"] == "no_exact_feature_pair"


def test_duplicate_feature_pairs_fail_closed(tmp_path):
    clinical, features = _inputs(tmp_path, feature_rows=[
        {"target1": "A", "target2": "B"}, {"target1": "B", "target2": "A"},
    ])
    with pytest.raises(ValueError, match="duplicate feature rows"):
        build_artifacts(clinical, features, tmp_path / "out")


def test_empty_pairwise_artifact_has_headers_schema_and_reason(tmp_path):
    clinical, features = _inputs(tmp_path)
    out = tmp_path / "out"
    counts = build_artifacts(clinical, features, out)
    with (out / "pairwise_comparisons.csv").open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert "label" in reader.fieldnames
        assert list(reader) == []
    schema = json.loads((out / "dataset_schema.json").read_text(encoding="utf-8"))
    assert schema["row_count"] == 0
    assert schema["empty_reason"] == "NO_DEFENSIBLE_PAIRWISE_ENDPOINT"
    assert counts["valid_unequal_label_comparisons"] == 0
    assert not counts["grouped_folds_feasible"]
    assert len([name for name in schema["columns"] if name.startswith("feature_delta_")]) == 11
    assert schema["columns"]["label"] == "int8"


def test_original_source_provenance_is_retained_but_legacy_rank_is_not_label(tmp_path):
    clinical, features = _inputs(tmp_path)
    out = tmp_path / "out"
    build_artifacts(clinical, features, out)
    with (out / "clinical_program_evidence.csv").open(encoding="utf-8", newline="") as handle:
        evidence = next(csv.DictReader(handle))
    assert evidence["source_url"] == "https://example.org/trial"
    assert evidence["source_quality_as_curated"] == "registry"
    assert "moderate" in evidence["source_confidence_assessment"]
    assert evidence["unresolved_source_conflict"].startswith("no additional conflict")
    assert evidence["stage_rank"] == "4"
    assert evidence["ordinal_endpoint_label"] == ""
    assert evidence["binary_endpoint_label"] == ""


def test_distinct_programs_sharing_pair_remain_separate(tmp_path):
    first = {
        "drug": "Program A", "target1": "A", "target2": "B", "indication": "NSCLC histology 1",
        "eligible_training": "yes", "source_url": "https://example.org/a",
    }
    second = {
        "drug": "Program B", "target1": "B", "target2": "A", "indication": "NSCLC histology 2",
        "eligible_training": "yes", "source_url": "https://example.org/b",
    }
    clinical, features = _inputs(tmp_path, clinical_rows=[first, second])
    out = tmp_path / "out"
    counts = build_artifacts(clinical, features, out)
    with (out / "clinical_program_evidence.csv").open(encoding="utf-8", newline="") as handle:
        evidence = list(csv.DictReader(handle))
    assert len(evidence) == 2
    assert evidence[0]["program_id"] != evidence[1]["program_id"]
    assert evidence[0]["canonical_target_pair"] == evidence[1]["canonical_target_pair"] == "A__B"
    assert counts["source_eligible_target_pair_groups"] == 1


def test_duplicate_program_record_fails_instead_of_mirroring_or_double_counting(tmp_path):
    row = {
        "drug": "Program A", "target1": "A", "target2": "B", "indication": "NSCLC same program",
        "eligible_training": "yes", "source_url": "https://example.org/a",
    }
    clinical, features = _inputs(tmp_path, clinical_rows=[row, row])
    with pytest.raises(ValueError, match="duplicate clinical program identity"):
        build_artifacts(clinical, features, tmp_path / "out")


def test_reproducibility_hashes_and_artifacts_repeat_across_fresh_version_dirs(tmp_path):
    clinical, features = _inputs(tmp_path)
    first, second = tmp_path / "run1", tmp_path / "run2"
    build_artifacts(clinical, features, first)
    build_artifacts(clinical, features, second)
    for name in sorted(path.name for path in first.iterdir()):
        assert (first / name).read_bytes() == (second / name).read_bytes()


def test_no_overwrite_of_versioned_artifact_directory(tmp_path):
    clinical, features = _inputs(tmp_path)
    out = tmp_path / "out"
    build_artifacts(clinical, features, out)
    marker = out / "marker.txt"
    marker.write_text("keep", encoding="utf-8")
    with pytest.raises(FileExistsError, match="refusing to overwrite"):
        build_artifacts(clinical, features, out)
    assert marker.read_text(encoding="utf-8") == "keep"
