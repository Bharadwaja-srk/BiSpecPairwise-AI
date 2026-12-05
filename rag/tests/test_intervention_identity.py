"""Regression tests for registry intervention identity resolution."""

import pytest

from rag.retrieval.intervention_identity import (
    resolve_intervention,
    resolve_registry_interventions,
)
from rag.retrieval.relevance import assess_source_relevance


def registry_item(name, cancer="NSCLC"):
    return {
        "title": f"Clinical trial in {cancer}",
        "text": f"Study of {name} in patients with {cancer}.",
        "source": "trial-registry",
        "metadata": {
            "retrieval_method": "clinicaltrials-v2",
            "registry_interventions": [
                {"type": "DRUG", "name": name}
            ],
        },
    }


@pytest.mark.parametrize(
    "name,targets,pmid",
    [
        ("KN046", ("CD274", "CTLA4"), "40108113"),
        ("Volrustomig", ("PDCD1", "CTLA4"), "41701940"),
        ("MEDI5752", ("PDCD1", "CTLA4"), "41701940"),
    ],
)
def test_verified_identity(name, targets, pmid):
    identity = resolve_intervention(name)
    assert identity["targets"] == targets
    assert identity["pmid"] == pmid


@pytest.mark.parametrize(
    "name",
    ["placebo", "Pembrolizumab", "", None, "KN046 unrelated text"],
)
def test_unknown_identity(name):
    assert resolve_intervention(name) is None


@pytest.mark.parametrize(
    "name,target1,target2,pmid",
    [
        ("KN046", "CD274", "CTLA4", "40108113"),
        ("KN046", "PD-L1", "CTLA-4", "40108113"),
        ("Volrustomig", "PDCD1", "CTLA4", "41701940"),
        ("MEDI5752", "PD-1", "CTLA-4", "41701940"),
        ("Volrustomig", "CTLA4", "PDCD1", "41701940"),
    ],
)
def test_registry_pair_match(name, target1, target2, pmid):
    result = assess_source_relevance(
        registry_item(name),
        cancer_type="NSCLC",
        target1=target1,
        target2=target2,
    )

    assert result["target_pair_relevance"] == "direct"
    assert result["indication_relevance"] == "direct"

    evidence = result["intervention_identity_evidence"]

    assert len(evidence) == 1
    assert evidence[0]["pmid"] == pmid
    assert evidence[0]["reference_url"] == (
        f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    )


@pytest.mark.parametrize(
    "name,target1,target2",
    [
        ("KN046", "PDCD1", "CTLA4"),
        ("Volrustomig", "CD274", "CTLA4"),
        ("placebo", "CD274", "CTLA4"),
        ("KN046", "CD274", "CD274"),
    ],
)
def test_wrong_pair_not_promoted(name, target1, target2):
    result = assess_source_relevance(
        registry_item(name),
        cancer_type="NSCLC",
        target1=target1,
        target2=target2,
    )

    assert result["target_pair_relevance"] != "direct"
    assert "intervention_identity_evidence" not in result


def test_enrollment_marker_not_intervention_target():
    item = registry_item("Volrustomig")
    item["text"] += " Enrollment requires PD-L1 expression below 50%."

    result = assess_source_relevance(
        item,
        cancer_type="NSCLC",
        target1="CD274",
        target2="CTLA4",
    )

    assert result["target_pair_relevance"] != "direct"
    assert "intervention_identity_evidence" not in result


def test_untrusted_precomputed_identity_not_used():
    item = registry_item("placebo")
    item["metadata"]["intervention_identities"] = [
        resolve_intervention("KN046")
    ]

    result = assess_source_relevance(
        item,
        cancer_type="NSCLC",
        target1="CD274",
        target2="CTLA4",
    )

    assert result["target_pair_relevance"] != "direct"
    assert "intervention_identity_evidence" not in result


def test_missing_registry_provenance():
    item = registry_item("KN046")
    item["metadata"].pop("retrieval_method")

    result = assess_source_relevance(
        item,
        cancer_type="NSCLC",
        target1="CD274",
        target2="CTLA4",
    )

    assert "intervention_identity_evidence" not in result


def test_duplicate_interventions_resolved_once():
    identities = resolve_registry_interventions([
        {"type": "DRUG", "name": "Volrustomig"},
        {"type": "DRUG", "name": "MEDI5752"},
    ])

    assert len(identities) == 1


def test_non_drug_intervention_ignored():
    assert resolve_registry_interventions([
        {"type": "OTHER", "name": "KN046"}
    ]) == []
