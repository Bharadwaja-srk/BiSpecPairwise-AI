"""Comprehensive synthetic-fixture & repo-audit tests for the BSPAI XGBoost pairwise pipeline."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from feature_engineering.feature_schema import FEATURE_ORDER
from ml.data.feature_contract import (
    FeatureStoreSnapshot,
    align_canonical_pair_features,
    compute_feature_delta,
    generate_canonical_pair_features,
    load_feature_store_dict,
)
from ml.data.pairwise import build_pairwise_df, prohibit_stage_rank
from ml.data.pairwise_loader import load_canonical_pairwise_dataset
from ml.evaluation.metrics import (
    arm_confounding_sensitivity,
    bootstrap_confidence_interval,
    brier_score_safe,
    log_loss_safe,
    orientation_symmetry_error,
    pairwise_concordance,
    transitivity_violation_rate,
)
from ml.evaluation.splitting import (
    LeakageEntityRecord,
    assign_connected_components,
    connected_component_cv_splits,
    connected_component_train_val_test_split,
    verify_zero_multi_axis_leakage,
)
from ml.labels.independence import audit_independence
from ml.labels.schema import (
    ComparisonDirection,
    EndpointDefinition,
    LabelOrigin,
    LabelRecord,
    LabelStatus,
    PairwiseComparisonRecord,
    ProvenanceStatus,
)
from ml.prediction.predict import predict_target_pair
from ml.training.config import XGBoostHyperparameters
from ml.training.readiness import (
    TrainingReadinessError,
    check_training_readiness,
    evaluate_repository_readiness,
)
from ml.training.train_pairwise import train_pairwise_df, train_pairwise_xgboost
from ml.training.train_xgboost import train as train_xgb


SYNTH_ENDPOINT = EndpointDefinition(
    endpoint_name="synthetic_response_rate",
    endpoint_definition="Synthetic higher_is_better efficacy score for software verification.",
    scientifically_approved=True,
    approval_reference="SYNTH-PROTO-001",
)


def _synth_feature_dict(seed_val: float, reverse_activity: bool = False) -> dict[str, float]:
    base = {
        "target_activity_1": seed_val if not reverse_activity else seed_val + 1.0,
        "target_activity_2": seed_val + 1.0 if not reverse_activity else seed_val,
        "single_ratio_max": min(0.95, max(0.05, 0.2 + 0.05 * seed_val)),
        "single_ratio_min": min(0.85, max(0.02, 0.1 + 0.03 * seed_val)),
        "double_positive": min(0.75, max(0.01, 0.05 + 0.02 * seed_val)),
        "safety_score": 0.1 * seed_val,
        "pathway_similarity": min(1.0, max(0.0, 0.1 * abs(seed_val))),
        "pathway_shared_count": float(max(0, int(abs(seed_val)))),
        "gene_embedding_similarity": 0.3,
        "gene_embedding_distance": 2.3,
        "pearson_correlation": max(-0.9, min(0.9, 0.05 * seed_val)),
    }
    return {name: base[name] for name in FEATURE_ORDER}


def _synth_label(
    label_id: str,
    pair: str,
    value: float | None,
    *,
    status: LabelStatus = LabelStatus.ACCEPTED,
    patient_group_id: str | None = None,
    study_group_id: str | None = None,
    program_id: str | None = None,
    sample_id: str | None = None,
    evidence_id: str | None = None,
    endpoint: EndpointDefinition = SYNTH_ENDPOINT,
) -> LabelRecord:
    return LabelRecord(
        label_id=label_id,
        target_pair=pair,
        indication="SYNTH_COHORT",
        dataset_id="SYNTH_DS_001",
        label_value=value,
        label_status=status,
        endpoint_name=endpoint.endpoint_name,
        endpoint_definition=endpoint.endpoint_definition,
        evidence_type="synthetic controlled study",
        evidence_source=f"https://example.org/synth/{evidence_id or label_id}",
        evidence_identifier=evidence_id or f"NCT0000{label_id}",
        evidence_date="2025-06-01",
        provenance_status=ProvenanceStatus.VERIFIED,
        scientific_review_status="APPROVED" if status == LabelStatus.ACCEPTED else "PENDING_REVIEW",
        scientific_review_reference="SYNTH-REV-001" if status == LabelStatus.ACCEPTED else None,
        label_origin=LabelOrigin.CLINICAL_EVIDENCE,
        patient_group_id=patient_group_id or f"PAT-{label_id}",
        study_group_id=study_group_id or f"STUDY-{label_id}",
        exclusion_reason="synthetic scope exclusion" if status == LabelStatus.REJECTED else None,
        source_metadata={
            "program_id": program_id or f"PROG-{label_id}",
            "sample_id": sample_id or f"SAMP-{label_id}",
        },
    )


def _synth_store(pairs_and_scores: list[tuple[str, float]], *, training_ready: bool = True) -> FeatureStoreSnapshot:
    rows = []
    for pair, score in pairs_and_scores:
        t1, t2 = pair.split("__")
        rows.append(
            {
                "target1": t1,
                "target2": t2,
                "tumor": "SYNTH_COHORT",
                "features": _synth_feature_dict(score),
                "missing_features": [],
                "feature_status": "complete",
                "readiness_status": "ready",
                "provenance": {"source": "synthetic_fixture"},
            }
        )
    return load_feature_store_dict(
        {
            "version": "synth_store/1.0",
            "dataset": "SYNTH_DS_001",
            "tumor": "SYNTH_COHORT",
            "feature_order": FEATURE_ORDER,
            "training_ready": training_ready,
            "rows": rows,
        }
    )


def test_canonical_feature_contract_alignment_and_delta():
    feats_reversed = _synth_feature_dict(2.0, reverse_activity=True)
    pair_id, vec = align_canonical_pair_features(
        feats_reversed, "ZETA", "ALPHA", indication="SYNTH_COHORT"
    )
    assert pair_id == "ALPHA__ZETA"
    # Reversed input ZETA, ALPHA aligns target_activity_1 -> ALPHA (was 2.0) and _2 -> ZETA (3.0)
    assert vec[0] == pytest.approx(2.0)
    assert vec[1] == pytest.approx(3.0)

    bad = dict(feats_reversed)
    bad["safety_score"] = float("nan")
    with pytest.raises(ValueError, match="non-finite"):
        align_canonical_pair_features(bad, "ALPHA", "ZETA", indication="SYNTH_COHORT")

    rng = np.random.default_rng(7)
    gen_pair, gen_vec, built = generate_canonical_pair_features(
        "BETA",
        "ALPHA",
        rng.normal(2.0, 0.5, 25),
        rng.normal(1.0, 0.5, 25),
        expr_tumor_1=3.0,
        expr_normal_1=1.0,
        expr_tumor_2=2.0,
        expr_normal_2=1.0,
        pathways={"PW1": {"ALPHA", "BETA"}},
        embeddings={"ALPHA": np.zeros(4), "BETA": np.ones(4)},
        indication="SYNTH_COHORT",
    )
    assert gen_pair == "ALPHA__BETA"
    assert gen_vec.shape == (11,)
    assert np.isfinite(gen_vec).all()
    assert built["safety_status"] == "calculated"

    delta = compute_feature_delta(gen_vec, vec, comparison_id="CMP-TEST", indication="SYNTH_COHORT")
    assert delta.shape == (11,)
    assert np.allclose(delta, gen_vec - vec)


def test_stage_rank_prohibited_everywhere():
    with pytest.raises(ValueError, match="stage_rank"):
        prohibit_stage_rank("stage_rank")

    df = pd.DataFrame({name: [0.1, 0.2, 0.3] for name in FEATURE_ORDER})
    df["stage_rank"] = [0, 1, 2]
    df["outcome_rank"] = [0, 1, 2]
    df["pair_id"] = ["A__B", "C__D", "E__F"]
    df["indication"] = ["SYNTH_TEST"] * 3

    with pytest.raises(ValueError, match="stage_rank"):
        build_pairwise_df(df, FEATURE_ORDER, rank_col="stage_rank")
    with pytest.raises(ValueError, match="stage_rank"):
        train_xgb(df, FEATURE_ORDER, label_col="stage_rank")
    with pytest.raises(ValueError, match="stage_rank"):
        train_pairwise_df(df, FEATURE_ORDER, rank_col="stage_rank")

    # Protected real indications cannot bypass readiness gates via train_pairwise_df.
    df_real = df.copy()
    df_real["indication"] = ["NSCLC"] * 3
    with pytest.raises(ValueError, match="protected indication NSCLC"):
        train_pairwise_df(df_real, FEATURE_ORDER, rank_col="outcome_rank")


def test_multi_axis_connected_components_and_zero_leakage():
    # Rows 0 & 1 mirror CMP-1 (A__B vs C__D).
    # Rows 2 & 3 mirror CMP-2 (E__F vs G__H), linked to CMP-1 via shared patient_group_id PAT-LINK!
    # Rows 4 & 5 mirror CMP-3 (I__J vs K__L), linked to CMP-2 via shared sample_id SAMP-LINK!
    # Rows 6 & 7 mirror CMP-4 (M__N vs O__P), completely independent.
    # Rows 8 & 9 mirror CMP-5 (Q__R vs S__T), completely independent.
    # Rows 10 & 11 mirror CMP-6 (U__V vs W__X), completely independent.
    records = [
        LeakageEntityRecord(0, "CMP-1", ("A__B", "C__D"), ("P1", "P2"), ("PAT-LINK",), ("S1",), ("ST1",), ("EV1",)),
        LeakageEntityRecord(1, "CMP-1", ("A__B", "C__D"), ("P1", "P2"), ("PAT-LINK",), ("S1",), ("ST1",), ("EV1",)),
        LeakageEntityRecord(2, "CMP-2", ("E__F", "G__H"), ("P3", "P4"), ("PAT-LINK",), ("SAMP-LINK",), ("ST2",), ("EV2",)),
        LeakageEntityRecord(3, "CMP-2", ("E__F", "G__H"), ("P3", "P4"), ("PAT-LINK",), ("SAMP-LINK",), ("ST2",), ("EV2",)),
        LeakageEntityRecord(4, "CMP-3", ("I__J", "K__L"), ("P5", "P6"), ("PAT3",), ("SAMP-LINK",), ("ST3",), ("EV3",)),
        LeakageEntityRecord(5, "CMP-3", ("I__J", "K__L"), ("P5", "P6"), ("PAT3",), ("SAMP-LINK",), ("ST3",), ("EV3",)),
        LeakageEntityRecord(6, "CMP-4", ("M__N", "O__P"), ("P7", "P8"), ("PAT4",), ("S4",), ("ST4",), ("EV4",)),
        LeakageEntityRecord(7, "CMP-4", ("M__N", "O__P"), ("P7", "P8"), ("PAT4",), ("S4",), ("ST4",), ("EV4",)),
        LeakageEntityRecord(8, "CMP-5", ("Q__R", "S__T"), ("P9", "P10"), ("PAT5",), ("S5",), ("ST5",), ("EV5",)),
        LeakageEntityRecord(9, "CMP-5", ("Q__R", "S__T"), ("P9", "P10"), ("PAT5",), ("S5",), ("ST5",), ("EV5",)),
        LeakageEntityRecord(10, "CMP-6", ("U__V", "W__X"), ("P11", "P12"), ("PAT6",), ("S6",), ("ST6",), ("EV6",)),
        LeakageEntityRecord(11, "CMP-6", ("U__V", "W__X"), ("P11", "P12"), ("PAT6",), ("S6",), ("ST6",), ("EV6",)),
    ]
    summary = assign_connected_components(records)
    # CMP-1, CMP-2, CMP-3 collapse into 1 connected component -> 4 components total.
    assert summary.n_components == 4
    assert summary.component_ids[0] == summary.component_ids[2] == summary.component_ids[4]
    assert len(set(summary.component_ids[6:])) == 3

    y = np.array([1, 0] * 6)
    plan = connected_component_train_val_test_split(
        records, y, test_size=0.25, val_size=0.25, seed=42
    )
    assert plan.is_leakage_free
    assert not (set(plan.train_components) & set(plan.val_components))
    assert not (set(plan.train_components) & set(plan.test_components))
    assert not (set(plan.val_components) & set(plan.test_components))

    folds, _ = connected_component_cv_splits(records, y=y, n_splits=4)
    assert len(folds) == 4
    for tr_idx, te_idx in folds:
        assert set(tr_idx.tolist()).isdisjoint(te_idx.tolist())
        # Rows 0..5 belong together strictly in either train or test.
        linked = {i for i in range(6)}
        assert linked.issubset(set(tr_idx.tolist())) or linked.issubset(set(te_idx.tolist()))

    # Direct leakage detection check across train/validation too.
    bad_parts = ["train"] * 12
    bad_parts[4] = "validation"
    issues = verify_zero_multi_axis_leakage(records, bad_parts)
    assert any("sample_group_id=SAMP-LINK" in msg for msg in issues)


def test_independence_audit_catches_program_sample_and_validation_overlap():
    l1 = _synth_label("L1", "A__B", 1.0, program_id="PROG-SHARED", sample_id="S-SHARED")
    l2 = _synth_label("L2", "C__D", 0.0, program_id="PROG-SHARED", sample_id="S-SHARED")
    rep = audit_independence(
        [l1, l2],
        split_assignments={"L1": "train", "L2": "validation"},
    )
    assert any("program=PROG-SHARED overlaps train/validation" in msg for msg in rep.issues)
    assert any("sample_group=S-SHARED overlaps train/validation" in msg for msg in rep.issues)


def test_loader_handles_positive_negative_tie_and_inconclusive_correctly():
    pairs = [("A__B", 5.0), ("C__D", -2.0), ("E__F", 5.0), ("G__H", 1.0)]
    store = _synth_store(pairs)
    l_pos = _synth_label("LP", "A__B", 1.0)
    l_neg = _synth_label("LN", "C__D", 0.0)
    l_tie = _synth_label("LT", "E__F", 1.0)
    l_inc = _synth_label("LI", "G__H", None, status=LabelStatus.PENDING_REVIEW)
    l_rej = _synth_label("LR", "I__J", None, status=LabelStatus.REJECTED)

    cmp_valid = PairwiseComparisonRecord(
        comparison_id="CMP-PN",
        label_id_a="LP",
        label_id_b="LN",
        endpoint_name=SYNTH_ENDPOINT.endpoint_name,
        endpoint_definition=SYNTH_ENDPOINT.endpoint_definition,
        direction=ComparisonDirection.A_GREATER_THAN_B,
        label_status=LabelStatus.ACCEPTED,
    )
    cmp_tie = PairwiseComparisonRecord(
        comparison_id="CMP-TIE",
        label_id_a="LP",
        label_id_b="LT",
        endpoint_name=SYNTH_ENDPOINT.endpoint_name,
        endpoint_definition=SYNTH_ENDPOINT.endpoint_definition,
        direction=ComparisonDirection.EQUAL,
        label_status=LabelStatus.UNCERTAIN,
    )

    ds = load_canonical_pairwise_dataset(
        indication="SYNTH_COHORT",
        endpoints=[SYNTH_ENDPOINT],
        labels=[l_pos, l_neg, l_tie, l_inc, l_rej],
        comparisons=[cmp_valid, cmp_tie],
        feature_store=store,
    )
    assert len(ds.positive_labels) == 2
    assert len(ds.negative_labels) == 1
    assert len(ds.tie_comparisons) == 1
    assert len(ds.inconclusive_labels) == 1
    assert len(ds.rejected_labels) == 1
    assert ds.n_accepted_comparisons == 1
    assert ds.X_diff.shape == (2, 11)
    assert ds.y.tolist() == [1, 0]


def test_xgboost_hyperparameters_presets_and_small_n_warnings():
    small_cfg = XGBoostHyperparameters.small_sample_regularized(seed=42)
    assert small_cfg.max_depth == 3
    assert small_cfg.reg_lambda == 5.0
    assert small_cfg.check_sample_size_suitability(12) == ()

    paper_cfg = XGBoostHyperparameters.paper_default(seed=42)
    warnings = paper_cfg.check_sample_size_suitability(12)
    assert any("max_depth=10" in w for w in warnings)

    with pytest.raises(ValueError, match="learning_rate"):
        XGBoostHyperparameters(learning_rate=0.0)


def _build_ready_synthetic_dataset(n_components: int = 8):
    # Construct 8 completely independent connected components -> 16 target pairs, 8 non-tied comparisons.
    pair_specs: list[tuple[str, float]] = []
    labels: list[LabelRecord] = []
    comparisons: list[PairwiseComparisonRecord] = []
    for k in range(n_components):
        p_pos = f"G{2*k:02d}A__G{2*k:02d}B"
        p_neg = f"G{2*k+1:02d}C__G{2*k+1:02d}D"
        pair_specs.append((p_pos, 3.0 + 0.3 * k))
        pair_specs.append((p_neg, -3.0 - 0.2 * k))
        la = _synth_label(
            f"LP{k}",
            p_pos,
            1.0,
            patient_group_id=f"PAT-C{k}",
            study_group_id=f"STUDY-C{k}",
            program_id=f"PROG-C{k}-A",
            sample_id=f"SAMP-C{k}-A",
            evidence_id=f"NCT-C{k}",
        )
        lb = _synth_label(
            f"LN{k}",
            p_neg,
            0.0,
            patient_group_id=f"PAT-C{k}",
            study_group_id=f"STUDY-C{k}",
            program_id=f"PROG-C{k}-B",
            sample_id=f"SAMP-C{k}-B",
            evidence_id=f"NCT-C{k}",
        )
        labels.extend([la, lb])
        comparisons.append(
            PairwiseComparisonRecord(
                comparison_id=f"CMP-C{k}",
                label_id_a=la.label_id,
                label_id_b=lb.label_id,
                endpoint_name=SYNTH_ENDPOINT.endpoint_name,
                endpoint_definition=SYNTH_ENDPOINT.endpoint_definition,
                direction=ComparisonDirection.A_GREATER_THAN_B,
                label_status=LabelStatus.ACCEPTED,
                evidence_source_ids=(f"NCT-C{k}",),
            )
        )
    store = _synth_store(pair_specs, training_ready=True)
    ds = load_canonical_pairwise_dataset(
        indication="SYNTH_COHORT",
        endpoints=[SYNTH_ENDPOINT],
        labels=labels,
        comparisons=comparisons,
        feature_store=store,
        sha256_manifest={"synthetic_fixture": "0" * 64},
    )
    return ds


def test_readiness_gates_block_missing_negative_or_unapproved_or_unready_store():
    ds = _build_ready_synthetic_dataset(n_components=6)
    # Missing scientific owner auth & external cohort -> BLOCKED
    blocked = check_training_readiness(ds, n_cv_splits=3)
    assert blocked.verdict == "BLOCKED"
    assert any("G1" in b for b in blocked.blockers)
    assert any("G8" in b for b in blocked.blockers)
    assert any("G10" in b for b in blocked.blockers)

    with pytest.raises(TrainingReadinessError):
        train_pairwise_xgboost(ds, n_cv_splits=3)

    # Unready store -> G6 BLOCKED even with governance signoff
    unready_store = load_feature_store_dict(
        {
            "version": "synth_store/1.0",
            "dataset": "SYNTH_DS_001",
            "tumor": "SYNTH_COHORT",
            "feature_order": FEATURE_ORDER,
            "training_ready": False,
            "rows": [
                {
                    "target1": r.raw_targets[0],
                    "target2": r.raw_targets[1],
                    "tumor": "SYNTH_COHORT",
                    "features": dict(zip(FEATURE_ORDER, r.vector.tolist())),
                    "missing_features": [],
                    "feature_status": "complete",
                }
                for r in ds.feature_store.rows_by_pair.values()
            ],
        }
    )
    ds_unready = load_canonical_pairwise_dataset(
        indication="SYNTH_COHORT",
        endpoints=[SYNTH_ENDPOINT],
        labels=ds.labels,
        comparisons=ds.comparisons,
        feature_store=unready_store,
    )
    rep_g6 = check_training_readiness(
        ds_unready,
        n_cv_splits=3,
        external_component_ids=["COMP-0005", "COMP-0006"],
        prediction_unit_reference="UNIT-SYNTH-1",
        scientific_owner_authorization="OWNER-SYNTH-1",
    )
    assert rep_g6.verdict == "BLOCKED"
    assert any("G6" in b for b in rep_g6.blockers)


def test_end_to_end_guarded_pairwise_xgboost_training_and_metrics():
    pytest.importorskip("xgboost")
    ds = _build_ready_synthetic_dataset(n_components=8)
    bundle = train_pairwise_xgboost(
        ds,
        hyperparameters=XGBoostHyperparameters.small_sample_regularized(seed=42),
        n_cv_splits=3,
        external_component_ids=["COMP-0007", "COMP-0008"],
        require_external_cohort=True,
        prediction_unit_reference="UNIT-SYNTH-1",
        scientific_owner_authorization="OWNER-SYNTH-1",
        seed=42,
    )
    assert bundle["kind"] == "xgboost_pairwise"
    assert bundle["n_pairs"] == 8
    assert bundle["reference"].shape == (11,)
    assert bundle["readiness_report"]["verdict"] == "READY"
    assert bundle["split_plan_summary"]["test_components"] == ["COMP-0007", "COMP-0008"]
    heldout = bundle["heldout_evaluation_summary"]
    assert 0.0 <= heldout["concordance"] <= 1.0
    assert np.isfinite(heldout["brier_score"])
    assert np.isfinite(heldout["log_loss"])
    assert heldout["symmetry"]["n_mirrored_pairs"] == 2
    assert "Internal Connected-Component Cross-Validation" in bundle["evaluation_markdown"]

    pred = predict_target_pair("G00A", "G00B", _synth_feature_dict(3.5), bundle)
    assert 0.0 <= pred["prediction_score"] <= 1.0


def test_structural_metrics_edge_cases():
    assert pairwise_concordance([1, 0, 1, 0], [0.9, 0.1, 0.8, 0.2], comparison_ids=["C1", "C1", "C2", "C2"]) == 1.0
    sym = orientation_symmetry_error(
        ["C1", "C1"], ["pair1_minus_pair2", "pair2_minus_pair1"], [0.8, 0.2]
    )
    assert sym["mean_symmetry_error"] == pytest.approx(0.0)
    trans = transitivity_violation_rate([("A", "B", 0.9), ("B", "C", 0.9), ("C", "A", 0.9)])
    assert trans["cyclic_violations"] == 1
    assert trans["violation_rate"] == pytest.approx(1.0)
    arm = arm_confounding_sensitivity(
        [1, 0, 1, 0], [0.9, 0.1, 0.8, 0.2], ["PDCD1__A", "B__C", "PDCD1__D", "E__F"], ["X__Y", "Z__W", "U__V", "Q__R"],
        dominance_threshold=0.4,
    )
    assert "PDCD1" in arm["dominant_targets"]
    ci = bootstrap_confidence_interval([0.7, 0.8, 0.9, 1.0], seed=42)
    assert ci["ci_low"] <= ci["mean"] <= ci["ci_high"]
    assert np.isfinite(brier_score_safe([0, 1], [0.1, 0.9]))
    assert np.isfinite(log_loss_safe([0, 1], [0.1, 0.9]))


def test_live_repository_readiness_strictly_blocked():
    report = evaluate_repository_readiness(".")
    assert report["verdict"] == "BLOCKED"
    assert report["training_authorized"] is False
    assert report["trained_model_artifacts"] == []
    assert report["curated_label_proposal"]["accepted_count"] == 0
    assert report["curated_label_proposal"]["non_null_value_count"] == 0
    assert report["curated_label_proposal"]["scientific_endpoint_registry"] == "NONE_APPROVED"
    assert report["nsclc_training_package"]["row_count"] == 0
    assert report["nsclc_training_package"]["empty_reason"] == "NO_DEFENSIBLE_PAIRWISE_ENDPOINT"
    assert report["feature_stores"]["PDAC"]["exists"] is False
    assert report["feature_stores"]["HNSCC"]["incomplete_pairs"] == 9
    assert report["feature_stores"]["NSCLC"]["training_ready"] is False
    assert report["feature_stores"]["HCC"]["training_ready"] is False
