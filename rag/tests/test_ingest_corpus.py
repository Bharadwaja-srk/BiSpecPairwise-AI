import json

import pytest

from scripts.ingest_corpus import load_documents


def test_curated_document_replaces_original_and_duplicate_curated_ids_fail(tmp_path):
    derived = tmp_path / "derived"
    derived.mkdir()
    (tmp_path / "source.json").write_text(
        json.dumps({"source_id": "fixture:1", "text": "Original text"}), encoding="utf-8"
    )
    curated = {"source_id": "fixture:1", "text": "Reviewed text"}
    (derived / "source.json").write_text(json.dumps(curated), encoding="utf-8-sig")

    assert load_documents(tmp_path) == [curated]

    (derived / "duplicate.json").write_text(json.dumps(curated), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate source_id fixture:1"):
        load_documents(tmp_path)
