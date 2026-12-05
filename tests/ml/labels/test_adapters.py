"""Synthetic adapter CSV fixtures; never written to scientific training artifacts."""
import csv

from ml.labels import AdapterStatus, adapt_all_datasets, adapt_dataset_labels


FIELDS = [
    "drug", "target1", "target2", "indication", "indication_scope",
    "stage_rank", "status", "evidence_date", "source_url",
    "verification_status", "eligible_training", "inclusion_rationale",
]


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def test_all_four_adapters_preserve_source_candidates_without_making_labels(tmp_path):
    rows = [
        {"drug":"N", "target1":"CD274", "target2":"CTLA4", "indication":"NSCLC trial",
         "indication_scope":"in-scope:NSCLC", "stage_rank":"1", "status":"active",
         "evidence_date":"2025-01-15", "source_url":"https://example.org/NCT12345678",
         "verification_status":"registry", "eligible_training":"yes"},
        {"drug":"H", "target1":"CD274", "target2":"CTLA4", "indication":"HCC trial",
         "indication_scope":"in-scope:liver-HCC", "stage_rank":"2", "status":"published",
         "evidence_date":"2025-01", "source_url":"https://example.org/NCT12345679",
         "verification_status":"peer-reviewed", "eligible_training":"yes"},
        {"drug":"P", "target1":"ERBB2", "target2":"ERBB3", "indication":"PDAC trial",
         "indication_scope":"in-scope:pancreatic", "stage_rank":"0", "status":"active",
         "evidence_date":"2025-02-01", "source_url":"https://example.org/NCT12345680",
         "verification_status":"registry", "eligible_training":"no",
         "inclusion_rationale":"source curation excluded"},
        {"drug":"S", "target1":"EGFR", "target2":"LGR5", "indication":"HNSCC trial",
         "indication_scope":"in-scope:HNSCC", "stage_rank":"1", "status":"recruiting",
         "evidence_date":"2025-03-01", "source_url":"https://example.org/NCT12345681",
         "verification_status":"registry", "eligible_training":"yes"},
    ]
    source = tmp_path / "synthetic_clinical.csv"
    write_rows(source, rows)

    results = adapt_all_datasets(clinical_path=source)
    assert [result.dataset_id for result in results] == [
        "GSE131907", "GSE156625", "GSE205013", "GSE164690"
    ]
    assert all(result.status == AdapterStatus.PENDING_REVIEW for result in results)
    candidates = [result.labels[0] for result in results]
    assert all(candidate.label_value is None for candidate in candidates)
    assert [candidate.label_status.value for candidate in candidates] == [
        "PENDING_REVIEW", "PENDING_REVIEW", "REJECTED", "PENDING_REVIEW"
    ]
    assert candidates[0].evidence_identifier == "NCT12345678"
    assert candidates[1].evidence_date is None
    assert candidates[2].label_status.value == "REJECTED"
    assert candidates[2].label_value is None
    assert "not a negative clinical label" in candidates[2].exclusion_reason
    assert all(candidate.source_metadata["legacy_stage_rank"] for candidate in candidates)


def test_missing_source_rows_return_blocked_not_negative_labels(tmp_path):
    source = tmp_path / "empty.csv"
    write_rows(source, [])
    result = adapt_dataset_labels("PDAC", clinical_path=source)
    assert result.status == AdapterStatus.BLOCKED
    assert result.labels == ()
    assert result.issues


def test_missing_source_file_is_blocked_and_unknown_adapter_is_rejected(tmp_path):
    missing = adapt_dataset_labels("HCC", clinical_path=tmp_path / "missing.csv")
    assert missing.status == AdapterStatus.BLOCKED
    import pytest
    with pytest.raises(ValueError, match="unsupported indication"):
        adapt_dataset_labels("UNKNOWN", clinical_path=tmp_path / "missing.csv")
