from copy import deepcopy

from rag.prompts.prompt_builder import (
    build_messages,
    build_evidence_blocks,
)
from rag.validation.citations import validate_claims


def document(sid, cid, text):
    return {
        "source_id": sid,
        "chunk_id": cid,
        "title": "Synthetic regression fixture",
        "source": "test-fixture",
        "text": text,
        "score": 0.8,
        "indication_relevance": "direct",
        "target_pair_relevance": "direct",
        "evidence_directness": "direct",
        "evidence_type": "clinical_trial",
        "evidence_types": ["clinical_trial"],
    }


def claim(sid, quote):
    return {
        "claim_id": "fixture-claim",
        "nature": "evidence",
        "claim": quote,
        "source_ids": [sid],
        "quotes": [
            {"source_id": sid, "quote": quote}
        ],
    }


def support_status(claim_data, evidence):
    result = validate_claims(
        [claim_data],
        evidence,
        embedder=None,
    )
    return result["claims"][0]["support_status"]


def test_omitted_source_cannot_be_verified():
    first = document(
        "fixture:first",
        "first",
        "Synthetic visible evidence for software testing.",
    )
    second = document(
        "fixture:second",
        "second",
        "Synthetic evidence belonging to an omitted source.",
    )

    messages, meta = build_messages(
        query="Synthetic regression",
        evidence=[first, second],
        max_context_chars=600,
    )

    assert meta["truncated"] is True
    assert meta["evidence_ids"] == ["fixture:first"]
    assert len(meta["visible_evidence"]) == 1
    assert second["text"] not in messages[-1]["content"]

    assert support_status(
        claim(second["source_id"], second["text"]),
        meta["visible_evidence"],
    ) == "unknown_source"


def test_hidden_text_cannot_be_verified():
    hidden = "Synthetic evidence beyond the visible text limit."

    item = document(
        "fixture:long",
        "long",
        ("Synthetic filler text. " * 200) + hidden,
    )

    messages, meta = build_messages(
        query="Synthetic truncation regression",
        evidence=[item],
    )

    assert meta["truncated"] is True
    assert hidden not in messages[-1]["content"]
    assert hidden not in meta["visible_evidence"][0]["text"]

    assert support_status(
        claim(item["source_id"], hidden),
        meta["visible_evidence"],
    ) == "quote_mismatch"


def test_visible_quote_remains_verifiable():
    text = "Synthetic visible quotation for regression testing."

    item = document("fixture:visible", "visible", text)

    messages, meta = build_messages(
        query="Synthetic visible quotation",
        evidence=[item],
    )

    assert text in messages[-1]["content"]

    assert support_status(
        claim(item["source_id"], text),
        meta["visible_evidence"],
    ) == "verified"


def test_zero_context_has_no_citable_evidence():
    item = document(
        "fixture:empty",
        "empty",
        "Synthetic evidence excluded by the context budget.",
    )

    _, meta = build_messages(
        query="Synthetic empty context",
        evidence=[item],
        max_context_chars=0,
    )

    assert meta["truncated"] is True
    assert meta["evidence_ids"] == []
    assert meta["visible_evidence"] == []

    assert support_status(
        claim(item["source_id"], item["text"]),
        meta["visible_evidence"],
    ) == "unknown_source"


def test_original_retrieved_evidence_is_not_modified():
    evidence = [
        document(
            "fixture:original",
            "original",
            "Synthetic filler text. " * 200,
        )
    ]

    original = deepcopy(evidence)

    _, meta = build_messages(
        query="Synthetic immutability regression",
        evidence=evidence,
    )

    assert evidence == original
    assert len(meta["visible_evidence"][0]["text"]) <= 2200
    assert len(evidence[0]["text"]) > 2200


def test_duplicate_source_chunks_preserve_visible_text():
    first = document(
        "fixture:shared",
        "first",
        "Synthetic quotation from the first visible chunk.",
    )
    second = document(
        "fixture:shared",
        "second",
        "Synthetic quotation from the second visible chunk.",
    )

    _, meta = build_messages(
        query="Synthetic shared source",
        evidence=[first, second],
    )

    assert len(meta["visible_evidence"]) == 2

    assert {
        row["chunk_id"]
        for row in meta["visible_evidence"]
    } == {"first", "second"}

    for item in [first, second]:
        assert support_status(
            claim(item["source_id"], item["text"]),
            meta["visible_evidence"],
        ) == "verified"


def test_truncation_marker_is_not_citable_source_text():
    item = document(
        "fixture:marker",
        "marker",
        "Synthetic filler text. " * 200,
    )

    _, meta = build_messages(
        query="Synthetic truncation marker",
        evidence=[item],
    )

    assert meta["truncated"] is True
    assert "[truncated]" not in meta["visible_evidence"][0]["text"]


def test_legacy_evidence_block_interface_remains_compatible():
    item = document(
        "fixture:legacy",
        "legacy",
        "Synthetic legacy interface compatibility test.",
    )

    block, ids, truncated = build_evidence_blocks([item])

    assert item["text"] in block
    assert ids == ["fixture:legacy"]
    assert truncated is False

def test_claim_relevance_is_independent_of_chunk_order():
    from rag.retrieval.relevance import aggregate_claim_relevance

    direct = document(
        "fixture:shared",
        "direct",
        "Synthetic direct evidence for regression testing.",
    )

    indirect = document(
        "fixture:shared",
        "indirect",
        "Synthetic indirect background for regression testing.",
    )

    for key in (
        "indication_relevance",
        "target_pair_relevance",
        "evidence_directness",
    ):
        indirect[key] = "indirect"

    request = claim("fixture:shared", direct["text"])

    forward = aggregate_claim_relevance(
        request, [direct, indirect]
    )

    reverse = aggregate_claim_relevance(
        request, [indirect, direct]
    )

    assert forward == reverse
    assert forward["evidence_directness"] == "direct"

    request = claim("fixture:shared", indirect["text"])

    result = aggregate_claim_relevance(
        request, [direct, indirect]
    )

    assert result["evidence_directness"] == "indirect"


def test_unmatched_quote_cannot_inherit_direct_relevance():
    from rag.retrieval.relevance import aggregate_claim_relevance

    item = document(
        "fixture:shared",
        "direct",
        "Synthetic visible evidence for regression testing.",
    )

    request = claim(
        "fixture:shared",
        "A quotation absent from the visible evidence.",
    )

    result = aggregate_claim_relevance(request, [item])

    assert result["evidence_directness"] == "unclear"


def test_ambiguous_unquoted_chunks_are_not_promoted():
    from rag.retrieval.relevance import aggregate_claim_relevance

    first = document(
        "fixture:shared", "first", "Synthetic first chunk."
    )

    second = document(
        "fixture:shared", "second", "Synthetic second chunk."
    )

    request = claim("fixture:shared", "")
    request["quotes"] = []

    result = aggregate_claim_relevance(
        request, [first, second]
    )

    assert result["evidence_directness"] == "unclear"

def test_trial_design_role_is_visible_to_llm():
    item = document(
        "fixture:design",
        "design",
        "Synthetic study design without reported outcomes.",
    )

    item["metadata"] = {
        "evidence_role": "trial_design",
        "reports_clinical_outcomes": False,
    }

    messages, meta = build_messages(
        query="Synthetic evidence role test",
        evidence=[item],
    )

    prompt = messages[-1]["content"]

    assert "evidence_role=trial_design" in prompt
    assert "reports_clinical_outcomes=false" in prompt
    assert "not observed efficacy" in prompt

    assert meta["visible_evidence"][0]["metadata"] == item["metadata"]


def test_intervention_provenance_survives_serialization():
    from rag.pipeline import _evidence_items

    item = document(
        "fixture:identity",
        "identity",
        "Synthetic intervention identity fixture.",
    )

    provenance = {
        "reference": "synthetic-test-reference",
    }

    item["intervention_identity_evidence"] = provenance

    messages, _ = build_messages(
        query="Synthetic provenance test",
        evidence=[item],
    )

    assert "intervention_identity_evidence=" in messages[-1]["content"]
    assert "synthetic-test-reference" in messages[-1]["content"]

    serialized = _evidence_items([item])[0]

    assert (
        serialized["metadata"]["intervention_identity_evidence"]
        == provenance
    )


def test_context_budget_counts_block_separators():
    evidence = [
        document(
            "fixture:first",
            "first",
            "Synthetic first context block.",
        ),
        document(
            "fixture:second",
            "second",
            "Synthetic second context block.",
        ),
    ]

    full, ids, truncated = build_evidence_blocks(evidence)

    assert len(ids) == 2
    assert truncated is False

    budget = len(full) - 1

    limited, ids, truncated = build_evidence_blocks(
        evidence,
        max_chars=budget,
    )

    assert len(limited) <= budget
    assert len(ids) == 1
    assert truncated is True


def test_archive_provenance_is_visible():
    item = document(
        "fixture:archive",
        "archive",
        "Synthetic archived source fixture.",
    )

    item["metadata"] = {
        "archive_url": "https://example.org/archive",
    }

    messages, _ = build_messages(
        query="Synthetic archive provenance test",
        evidence=[item],
    )

    assert (
        "archive_url=https://example.org/archive"
        in messages[-1]["content"]
    )
