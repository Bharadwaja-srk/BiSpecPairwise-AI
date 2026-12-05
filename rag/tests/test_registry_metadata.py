"""Offline regression tests for registry metadata handling."""

import httpx
import pytest

from scripts.fetch_corpus import fetch_trial
from rag.retrieval.relevance import assess_source_relevance


def classify(metadata, text=""):
    return assess_source_relevance(
        {
            "source": "trial-registry",
            "title": "Clinical trial in PDAC",
            "text": text,
            "metadata": metadata,
        },
        cancer_type="PDAC",
        target1="CD274",
        target2="CTLA4",
    )


@pytest.mark.parametrize("value", [None, "", "2024-99", "2099-01"])
def test_unavailable_registry_dates(value):
    assert classify(
        {"status_verified_date": value}
    )["trial_status_freshness"] == "unavailable"


def test_missing_registry_metadata():
    assert classify({})["trial_status_freshness"] == "unavailable"


def test_legacy_registry_date():
    result = classify({}, "Registry updated: 2024-03")
    assert result["trial_status_as_of"] == "2024-03"


def test_structured_date_precedence():
    result = classify(
        {"status_verified_date": "2024-03"},
        "Registry updated: 2025-01",
    )
    assert result["trial_status_as_of"] == "2024-03"


def test_fetcher_preserves_registry_verification_date():
    # Synthetic fixture for software testing only.
    payload = {
        "protocolSection": {
            "identificationModule": {
                "nctId": "NCT00000000",
                "briefTitle": "Synthetic clinical trial fixture",
            },
            "statusModule": {
                "overallStatus": "UNKNOWN",
                "statusVerifiedDate": "2024-03",
            },
            "descriptionModule": {
                "briefSummary": "Synthetic test fixture.",
            },
        }
    }

    def handler(request):
        return httpx.Response(200, json=payload)

    with httpx.Client(
        transport=httpx.MockTransport(handler)
    ) as client:
        doc = fetch_trial(client, "NCT00000000")

    assert doc["metadata"]["status_verified_date"] == "2024-03"
    assert doc["metadata"]["status"] == "UNKNOWN"

    doc["source"] = "trial-registry"

    labels = assess_source_relevance(
        doc,
        cancer_type="PDAC",
        target1="CD274",
        target2="CTLA4",
    )

    assert labels["trial_status_as_of"] == "2024-03"
