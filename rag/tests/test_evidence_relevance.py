"""Regression tests for source relevance labels, ranking, and evidence-type safeguards."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from rag.retrieval.relevance import assess_source_relevance, rank_evidence
from rag.validation.citations import validate_claims


KN046_HCC = {
    "source_id": "PMID:39920148",
    "title": "KN046 (anti-PD-L1/CTLA-4 bispecific) + lenvatinib in advanced HCC phase II",
    "source": "paper",
    "text": (
        "The anti-PD-L1/CTLA-4 bispecific antibody KN046 plus lenvatinib in advanced "
        "unresectable or metastatic hepatocellular carcinoma: a phase II trial. "
        "This open-label phase II trial (NCT04542837) evaluated the efficacy and safety "
        "of KN046 combined with lenvatinib in patients with advanced hepatocellular "
        "carcinoma (HCC). Fifty-five participants were enrolled. The ORR was 45.5%; "
        "median progression-free survival was 11.0 months; median overall survival was "
        "16.4 months. Treatment-related adverse events occurred in 100% of participants."
    ),
    "metadata": {"source_id": "PMID:39920148"},
    "score": 0.71,
}


class FakeStore:
    def __init__(self, hits):
        self.hits = hits
        self.requested_candidates = None

    def count(self):
        return len(self.hits)

    def fingerprints(self):
        return ["test-fingerprint"]

    def search(self, query_vector, top_k=5):
        self.requested_candidates = top_k
        return self.hits[:top_k]


class FakeEmbedder:
    provider = "test"

    def embed(self, text):
        return [1.0, 0.0]

    def config_fingerprint(self):
        return "test-fingerprint"


class OrthogonalEmbedder:
    def embed(self, text):
        return [0.0, 1.0] if "claim" in text.lower() else [1.0, 0.0]


def test_kn046_hcc_source_is_direct_pair_relevant_clinical_evidence():
    labels = assess_source_relevance(
        KN046_HCC, cancer_type="HCC", target1="CD274", target2="CTLA4"
    )
    assert labels == {
        "indication_relevance": "direct",
        "target_pair_relevance": "direct",
        "evidence_directness": "direct",
        "evidence_scope": "direct",
        "evidence_type": "clinical_trial",
        "evidence_types": ["clinical_trial"],
    }


def _indexed_source(source_id: str) -> dict:
    store = json.loads((Path(__file__).parents[2] / "data/rag_store/vector_store.json").read_text(encoding="utf-8"))
    return next(row for row in store if row.get("source_id") == source_id)


@pytest.mark.external_artifact
def test_indexed_enreach_pdac_kn046_is_direct_for_cd274_ctla4_and_status_is_dated_stale():
    source = _indexed_source("NCT05149326")
    labels = assess_source_relevance(
        source, cancer_type="PDAC", target1="CD274", target2="CTLA4"
    )
    assert labels["indication_relevance"] == "direct"
    assert labels["target_pair_relevance"] == "direct"
    assert labels["evidence_directness"] == "direct"
    assert labels["evidence_type"] == "clinical_trial"
    assert labels["trial_status_as_of"] == "2024-03"
    assert labels["trial_status_freshness"] == "stale"


@pytest.mark.external_artifact
def test_indexed_nci_pancreatic_cancer_is_not_pdac_specific():
    source = _indexed_source("NCI-zenocutuzumab-2025")
    labels = assess_source_relevance(
        source, cancer_type="PDAC", target1="CD274", target2="CTLA4"
    )
    # The NCI article identifies pancreatic cancer broadly,
    # not pancreatic ductal adenocarcinoma specifically.
    assert labels["indication_relevance"] == "indirect"
    assert labels["target_pair_relevance"] == "indirect"
    assert labels["evidence_directness"] == "indirect"


@pytest.mark.external_artifact
def test_indexed_volrustomig_nsclc_does_not_conflate_pd1_with_pdl1():
    source = _indexed_source("NCT05984277")
    labels = assess_source_relevance(
        source, cancer_type="PDAC", target1="CD274", target2="CTLA4"
    )
    assert labels["indication_relevance"] == "indirect"
    assert labels["target_pair_relevance"] == "indirect"
    assert labels["evidence_directness"] == "indirect"


@pytest.mark.external_artifact
def test_indexed_fda_overview_is_general_background_with_unclear_pair():
    source = _indexed_source("FDA-spotlight-bsAb")
    labels = assess_source_relevance(
        source, cancer_type="PDAC", target1="CD274", target2="CTLA4"
    )
    assert labels["target_pair_relevance"] == "unclear"
    assert labels["evidence_type"] == "regulatory"
    assert labels["evidence_directness"] == "indirect"


@pytest.mark.external_artifact
def test_indexed_bispec_pairwise_paper_is_methodological_not_clinical_pair_evidence():
    source = _indexed_source("doi:10.1007/s00432-024-05740-3")
    labels = assess_source_relevance(
        source, cancer_type="PDAC", target1="CD274", target2="CTLA4"
    )
    assert labels["evidence_type"] == "other"
    assert labels["evidence_directness"] != "direct"


def test_independent_mentions_of_both_targets_are_unclear_not_direct():
    source = {
        "title": "General immune checkpoint review",
        "text": "PD-L1 expression was measured in one cohort. CTLA4 expression was separately described in another cohort.",
        "source": "paper",
    }
    labels = assess_source_relevance(
        source, cancer_type="PDAC", target1="CD274", target2="CTLA4"
    )
    assert labels["target_pair_relevance"] == "unclear"


def test_same_sentence_separate_measurements_are_not_bispecific_pair_evidence():
    source = {
        "title": "General checkpoint study",
        "text": "In a bispecific-antibody cohort, CD274 and CTLA4 expression were measured separately.",
        "source": "paper",
    }
    labels = assess_source_relevance(
        source, cancer_type="PDAC", target1="CD274", target2="CTLA4"
    )
    assert labels["target_pair_relevance"] == "unclear"


def test_pd1_and_ctla4_intervention_is_not_cd274_and_ctla4_pair():
    source = {
        "title": "PD-1 x CTLA-4 bispecific trial in PDAC",
        "text": "A clinical trial evaluated a PD-1/CTLA4 bispecific intervention in PDAC patients.",
        "source": "trial-registry",
    }
    labels = assess_source_relevance(
        source, cancer_type="PDAC", target1="CD274", target2="CTLA4"
    )
    assert labels["indication_relevance"] == "direct"
    assert labels["target_pair_relevance"] == "indirect"


@pytest.mark.external_artifact
def test_pd1_alias_maps_to_pdcd1_for_its_own_target_pair():
    source = _indexed_source("NCT05984277")
    labels = assess_source_relevance(
        source, cancer_type="NSCLC", target1="PDCD1", target2="CTLA4"
    )
    assert labels["indication_relevance"] == "direct"
    assert labels["target_pair_relevance"] == "direct"
    assert labels["evidence_directness"] == "direct"


def test_other_cancer_source_keeps_indirect_pair_evidence():
    source = {
        "title": "KN046 plus chemotherapy in metastatic NSCLC: phase II trial",
        "text": "KN046 is a bispecific antibody against PD-L1 and CTLA-4; participants had NSCLC.",
        "source": "paper",
    }
    labels = assess_source_relevance(
        source, cancer_type="HCC", target1="CD274", target2="CTLA4"
    )
    assert labels["indication_relevance"] == "indirect"
    assert labels["target_pair_relevance"] == "direct"
    assert labels["evidence_directness"] == "indirect"
    assert labels["evidence_type"] == "clinical_trial"


def test_unrelated_pair_in_hcc_is_not_pair_direct():
    source = {
        "title": "HCC study of HER2 and HER3 targeting",
        "text": "A phase II trial evaluated a HER2/HER3 bispecific antibody in hepatocellular carcinoma.",
        "source": "paper",
    }
    labels = assess_source_relevance(
        source, cancer_type="HCC", target1="CD274", target2="CTLA4"
    )
    assert labels["indication_relevance"] == "direct"
    assert labels["target_pair_relevance"] == "indirect"
    assert labels["evidence_directness"] == "indirect"


def test_citation_can_be_correct_while_biological_pair_relevance_is_unclear():
    source = {
        "source_id": "PMID:2", "title": "Phase II HCC lenvatinib study",
        "text": "A phase II study enrolled patients with HCC and evaluated lenvatinib.",
        "source": "paper",
    }
    labels = assess_source_relevance(
        source, cancer_type="HCC", target1="CD274", target2="CTLA4"
    )
    claim = {
        "claim_id": "c1", "claim": "A Phase II study enrolled patients with HCC.",
        "nature": "evidence", "source_ids": ["PMID:2"],
        "quotes": [{"source_id": "PMID:2", "quote": "A phase II study enrolled patients with HCC"}],
    }
    validation = validate_claims([claim], [source], min_quote_chars=20)
    assert validation["claims"][0]["support_status"] == "verified"
    assert labels["indication_relevance"] == "direct"
    assert labels["target_pair_relevance"] == "unclear"
    assert labels["evidence_directness"] == "unclear"


def test_unsupported_claim_stays_unsupported_even_when_source_is_topically_direct():
    source = {**KN046_HCC}
    source["source_id"] = "PMID:39920148"
    claim = {
        "claim_id": "c2", "claim": "unsupported biological claim about this pair",
        "nature": "evidence", "source_ids": ["PMID:39920148"],
        "quotes": [{"source_id": "PMID:39920148", "quote": "Fifty-five participants were enrolled."}],
    }
    validation = validate_claims(
        [claim], [source], embedder=OrthogonalEmbedder(), support_threshold=0.35, min_quote_chars=20
    )
    labels = assess_source_relevance(
        source, cancer_type="HCC", target1="CD274", target2="CTLA4"
    )
    assert labels["evidence_directness"] == "direct"
    assert validation["claims"][0]["support_status"] == "unsupported"


def test_clinical_trial_is_not_misclassified_as_preclinical_from_background_text():
    source = {
        **KN046_HCC,
        "text": KN046_HCC["text"] + " Earlier in-vitro experiments were described in background literature.",
    }
    labels = assess_source_relevance(
        source, cancer_type="HCC", target1="CD274", target2="CTLA4"
    )
    assert labels["evidence_type"] == "clinical_trial"
    assert "in_vitro" not in labels["evidence_types"]


def test_retrieval_reranks_direct_evidence_without_changing_output_top_k():
    unrelated = {
        "source_id": "PMID:other", "title": "HCC lenvatinib trial",
        "text": "Phase II HCC study of lenvatinib.", "source": "paper", "score": 0.75,
    }
    direct = {**KN046_HCC, "score": 0.70}
    store = FakeStore([unrelated, direct])
    from rag.retrieval.retriever import retrieve_query

    hits = retrieve_query(
        "HCC CD274 CTLA4", top_k=1, embedder=FakeEmbedder(), store=store,
        cancer_type="HCC", target1="CD274", target2="CTLA4",
    )
    assert store.requested_candidates == 2  # bounded reranking pool, requested output remains one
    assert len(hits) == 1
    assert hits[0]["source_id"] == "PMID:39920148"
    assert hits[0]["evidence_directness"] == "direct"
    assert hits[0]["score"] == 0.70  # original semantic score is preserved


def test_retrieve_route_forwards_indication_and_pair_to_relevance_ranker(monkeypatch):
    import rag.app as app_module
    import rag.retrieval.retriever as retriever
    from rag.schemas import RetrieveRequest

    captured = {}

    def fake_retrieve(query, *, top_k, cancer_type, target1, target2):
        captured.update(cancer_type=cancer_type, target1=target1, target2=target2, top_k=top_k, query=query)
        return []

    monkeypatch.setattr(app_module, "get_config", lambda: type("Config", (), {"max_top_k": 5})())
    monkeypatch.setattr(retriever, "retrieve_query", fake_retrieve)
    response = app_module.retrieve(RetrieveRequest(target1="CD274", target2="CTLA4", cancer_type="HCC"))

    assert captured["cancer_type"] == "HCC"
    assert captured["target1"] == "CD274" and captured["target2"] == "CTLA4"
    assert response["top_k"] == 5
    assert "cancer type HCC" in response["query"]


def test_pair_types_remain_explicit_in_prompt_and_single_arm_does_not_prove_synergy():
    from rag.prompts.prompt_builder import SYSTEM_PROMPT, build_evidence_blocks

    assert "single-arm combination study cannot isolate" in SYSTEM_PROMPT
    assert "prove therapeutic synergy" in " ".join(SYSTEM_PROMPT.split())
    assert "Never describe a clinical study as preclinical" in SYSTEM_PROMPT
    assert "never swap PD-1 and PD-L1" in SYSTEM_PROMPT
    assert "Never present a 2024 registry status as current in 2026" in SYSTEM_PROMPT
    assert "CD274 encodes PD-L1" in SYSTEM_PROMPT
    normalized_prompt = " ".join(SYSTEM_PROMPT.split())
    assert "PDCD1 encodes PD-1" in normalized_prompt
    assert "CTLA4 encodes the inhibitory CTLA-4 receptor" in normalized_prompt
    evidence = {**KN046_HCC, **assess_source_relevance(KN046_HCC, cancer_type="HCC", target1="CD274", target2="CTLA4")}
    block, _, _ = build_evidence_blocks([evidence])
    assert "indication_relevance=direct" in block
    assert "target_pair_relevance=direct" in block
    assert "evidence_type=clinical_trial" in block


@pytest.mark.external_artifact
def test_registry_status_metadata_is_rendered_as_historical_in_prompt():
    from rag.prompts.prompt_builder import build_evidence_blocks

    source = _indexed_source("NCT05149326")
    source.update(assess_source_relevance(source, cancer_type="PDAC", target1="CD274", target2="CTLA4"))
    block, _, _ = build_evidence_blocks([source])
    assert "trial_status_as_of=2024-03" in block
    assert "trial_status_freshness=stale" in block


@pytest.mark.external_artifact
def test_indexed_enrgy_design_explicitly_identifies_pdac():
    source = _indexed_source("PMID:38348690")

    labels = assess_source_relevance(
        source,
        cancer_type="PDAC",
        target1="ERBB2",
        target2="ERBB3",
    )

    assert labels["indication_relevance"] == "direct"
    assert labels["target_pair_relevance"] == "direct"
    assert source["metadata"]["evidence_role"] == "trial_design"
    assert source["metadata"]["reports_clinical_outcomes"] is False


@pytest.mark.external_artifact
def test_indexed_enrgy_design_does_not_support_unrelated_pair():
    source = _indexed_source("PMID:38348690")

    labels = assess_source_relevance(
        source,
        cancer_type="PDAC",
        target1="CD274",
        target2="CTLA4",
    )

    assert labels["indication_relevance"] == "direct"
    assert labels["target_pair_relevance"] == "indirect"
    assert labels["evidence_directness"] == "indirect"


@pytest.mark.external_artifact
def test_indexed_enrgy_outcomes_preserve_indication_specificity():
    source = _indexed_source("PMID:39908431")

    labels = assess_source_relevance(
        source,
        cancer_type="PDAC",
        target1="ERBB2",
        target2="ERBB3",
    )

    assert labels["indication_relevance"] == "indirect"
    assert labels["target_pair_relevance"] == "direct"
    assert source["metadata"]["evidence_role"] == "clinical_outcomes"
    assert source["metadata"]["reports_clinical_outcomes"] is True
