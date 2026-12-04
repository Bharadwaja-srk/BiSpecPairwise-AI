"""Evaluation-code fixtures: pairwise transform, leakage-safe splits, metrics.

Small controlled arrays only — no biological data, no trained artifacts.
These tests establish that the evaluation machinery is correct; they say
nothing about real predictive accuracy.
"""
import numpy as np
import pytest

pytest.importorskip("sklearn")


def test_build_pairwise_ties_skipped_and_mirrored():
    from ml.data.pairwise import build_pairwise

    X = np.array([[3.0, 0.0], [1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    ranks = np.array([0, 1, 1, 2])
    out = build_pairwise(X, ranks, seed=0)
    # combos with unequal ranks: (0,1),(0,2),(0,3),(1,3),(2,3) = 5
    assert out["n_pairs"] == 5
    assert out["X_diff"].shape == (10, 2)
    assert set(np.unique(out["y"])) == {0, 1}
    # mirrored rows sum to zero diff
    assert np.allclose(out["X_diff"][0::2] + out["X_diff"][1::2], 0.0)
    assert (out["y"][0::2] == 1).all() or (out["y"][0::2] == 0).all()


def test_build_pairwise_max_pairs_reproducible():
    from ml.data.pairwise import build_pairwise

    rng = np.random.default_rng(0)
    X = rng.normal(size=(8, 4))
    ranks = np.array([0, 0, 1, 1, 2, 2, 3, 4])
    a = build_pairwise(X, ranks, max_pairs=6, seed=7)
    b = build_pairwise(X, ranks, max_pairs=6, seed=7)
    assert a["n_pairs"] == 6
    assert np.array_equal(a["X_diff"], b["X_diff"])


def test_group_split_keeps_pairs_together():
    from ml.data.pairwise import group_split

    ids = ["P1", "P1", "P2", "P2", "P3", "P3", "P4", "P4"]
    for tr, te in group_split(ids, n_splits=2, seed=0):
        assert set(ids[i] for i in tr).isdisjoint({ids[i] for i in te})


def test_group_split_rejects_infeasible_folds_without_fallback():
    from ml.data.pairwise import group_split

    with pytest.raises(ValueError, match="cannot make"):
        group_split(["A__B", "A__B", "C__D"], n_splits=3)


def test_cross_validate_rejects_nonfinite_features_before_fit():
    from ml.evaluation.cross_validation import cross_validate

    called = []
    def should_not_fit():
        called.append(True)
        raise AssertionError("test must not fit")

    X = np.array([[1.0], [np.nan], [3.0], [4.0]])
    with pytest.raises(ValueError, match="non-finite"):
        cross_validate(X, np.array([0, 1, 0, 1]), should_not_fit,
                       groups=["A", "B", "C", "D"], n_splits=2)
    assert called == []


def test_cross_validate_requires_canonical_groups():
    from ml.evaluation.cross_validation import cross_validate

    with pytest.raises(ValueError, match="requires canonical target-pair groups"):
        cross_validate(np.ones((4, 2)), np.array([0, 1, 0, 1]), lambda: None, n_splits=2)


def test_evaluate_proba_perfect_and_report_keys():
    from ml.evaluation.evaluate import evaluate_proba

    y = np.array([0, 0, 1, 1])
    out = evaluate_proba(y, np.array([0.1, 0.2, 0.8, 0.9]))
    assert out["auc"] == 1.0
    assert out["accuracy"] == 1.0
    assert out["confusion_matrix"] == [[2, 0], [0, 2]]
    single = evaluate_proba(np.array([1, 1]), np.array([0.9, 0.8]))
    assert np.isnan(single["auc"])  # single-class -> NaN, never forced to 0


def test_ndcg_perfect_is_one_and_mrr_sane():
    from ml.evaluation.metrics import mrr, ndcg

    assert ndcg([3, 2, 1, 0]) == 1.0
    assert ndcg([0, 0, 3]) < 1.0
    assert mrr([1]) == 1.0
    assert mrr([2]) == 0.5
    assert mrr([]) == 0.0


def _mkrow(t1, t2, scope, rank):
    return {"target1": t1, "target2": t2, "indication_scope": scope,
            "stage_rank": rank,
            "pair": "__".join(sorted([t1, t2]))}


def _mkstore(*pairs):
    return {"dummy": {p: {"target1": p.split("__")[0], "target2": p.split("__")[1],
            "features": {k: 0.5 for k in
            ["target_activity_1", "target_activity_2", "single_ratio_max",
             "single_ratio_min", "double_positive", "safety_score",
             "pathway_similarity", "pathway_shared_count",
             "gene_embedding_similarity", "gene_embedding_distance",
             "pearson_correlation"]}, "missing_features": []} for p in pairs}}


def test_pilot_assemble_preserves_conflicting_programs_and_excludes_pair():
    from ml.evaluation.pilot import SCOPE_STORES, assemble

    h_store, c_store = _mkstore("A__B"), _mkstore("C__D")
    stores = {SCOPE_STORES["in-scope:HNSCC"][1]: h_store["dummy"],
              SCOPE_STORES["in-scope:liver-HCC"][1]: c_store["dummy"]}
    rows = [_mkrow("A", "B", "in-scope:HNSCC", 2),
            _mkrow("A", "B", "in-scope:HNSCC", 1),  # advanced wins
            _mkrow("C", "D", "in-scope:liver-HCC", 2),
            _mkrow("E", "F", "in-scope:NSCLC", 0)]  # no store -> incomplete
    out = assemble(rows, stores)
    assert len(out["representatives"]) == 3
    assert len(out["attached"]) == 2
    assert len(out["incomplete"]) == 1
    assert len(out["label_conflicts"]) == 1
    assert out["representatives"][("A__B", "in-scope:HNSCC")]["training_eligible"] is False
    assert out["representatives"][("A__B", "in-scope:HNSCC")]["stage_rank"] is None
    assert out["comparisons"] == []  # distinct spaces, distinct ranks untouched


def test_pilot_assemble_orients_only_target_activity_to_canonical_order():
    from ml.evaluation.pilot import SCOPE_STORES, assemble
    from feature_engineering.feature_schema import FEATURE_ORDER

    path = SCOPE_STORES["in-scope:NSCLC"][1]
    pairs = [("PDCD1", "CTLA4"), ("PDCD1", "LAG3")]
    rows = []
    store = {}
    for i, (left, right) in enumerate(pairs):
        pair = "__".join(sorted((left, right)))
        rows.append({**_mkrow(left, right, "in-scope:NSCLC", i),
                     "source_url": f"https://source.test/{i}",
                     "indication": f"NSCLC subgroup {i}"})
        values = {name: float(i + 1) for name in FEATURE_ORDER}
        values["target_activity_1"] = 10.0 + i
        values["target_activity_2"] = 20.0 + i
        store[pair] = {"target1": left, "target2": right,
                       "features": values, "missing_features": [],
                       "provenance": {"marker": i}}

    out = assemble(rows, {path: store})
    assert len(out["attached"]) == 2
    by_pair = {row["pair"]: row for row in out["attached"]}
    assert by_pair["CTLA4__PDCD1"]["features"][0:2] == [20.0, 10.0]
    assert by_pair["LAG3__PDCD1"]["features"][0:2] == [21.0, 11.0]
    assert by_pair["CTLA4__PDCD1"]["features"][2:] == [1.0] * 9
    assert by_pair["CTLA4__PDCD1"]["clinical_target_pair_original"] == ("PDCD1", "CTLA4")
    assert by_pair["CTLA4__PDCD1"]["feature_target_pair_original"] == ("PDCD1", "CTLA4")
    assert by_pair["CTLA4__PDCD1"]["clinical_source_record_ids"] == ["https://source.test/0"]


def test_same_pair_same_rank_programs_are_preserved_as_one_group():
    from ml.evaluation.pilot import SCOPE_STORES, assemble

    path = SCOPE_STORES["in-scope:NSCLC"][1]
    pair = "PDCD1__TIGIT"
    rows = [
        {**_mkrow("PDCD1", "TIGIT", "in-scope:NSCLC", 1), "drug": "rilvegostomig",
         "indication": "squamous ARTEMIDE-Lung02 NCT06692738", "source_url": "https://source.test/lung02"},
        {**_mkrow("TIGIT", "PDCD1", "in-scope:NSCLC", 1), "drug": "rilvegostomig",
         "indication": "non-squamous ARTEMIDE-Lung03 NCT06627647", "source_url": "https://source.test/lung03"},
        {**_mkrow("A", "B", "in-scope:NSCLC", 2), "source_url": "https://source.test/other"},
    ]
    store = _mkstore(pair, "A__B")["dummy"]
    out = assemble(rows, {path: store})
    attached = next(row for row in out["attached"] if row["pair"] == pair)
    assert attached["training_eligible"] is True
    assert attached["program_count"] == 2
    assert ["ARTEMIDE-Lung02" in p["indication"] for p in attached["clinical_programs"]] == [True, False]
    assert attached["source_record_ids"] == ["NCT06692738", "NCT06627647"]
    assert len(out["representatives"]) == 2  # two pair groups, three program records
    comparison = next(c for c in out["comparisons"] if pair in (c["pair1_id"], c["pair2_id"]))
    source_field = "source_record_id_1" if comparison["pair1_id"] == pair else "source_record_id_2"
    assert comparison[source_field] == ["NCT06692738", "NCT06627647"]


def test_pilot_assemble_counts_cross_rank_within_space():
    from ml.evaluation.pilot import SCOPE_STORES, assemble

    h_store = _mkstore("A__B", "C__D")
    stores = {SCOPE_STORES["in-scope:HNSCC"][1]: h_store["dummy"]}
    rows = [_mkrow("A", "B", "in-scope:HNSCC", 0),
            _mkrow("C", "D", "in-scope:HNSCC", 2)]
    out = assemble(rows, stores)
    assert len(out["comparisons"]) == 1


def test_pairwise_indication_scope_orientation_and_metadata():
    from ml.data.pairwise import build_pairwise

    X = np.array([[2.0] * 11, [1.0] * 11, [7.0] * 11])
    built = build_pairwise(
        X, [0, 2, 1], ["B__C", "D__E", "F__G"],
        indications=["NSCLC", "NSCLC", "HCC"],
        feature_names=[
            "target_activity_1", "target_activity_2", "single_ratio_max",
            "single_ratio_min", "double_positive", "safety_score",
            "pathway_similarity", "pathway_shared_count",
            "gene_embedding_similarity", "gene_embedding_distance",
            "pearson_correlation",
        ],
        source_ids=["src1", "src2", "src3"],
        target_pairs=[("B", "C"), ("D", "E"), ("F", "G")],
    )
    assert built["n_pairs"] == 1
    assert len(built["X_diff"]) == 2
    assert built["y"].tolist() == [1, 0]
    assert built["metadata"][0]["indication"] == "NSCLC"
    assert built["metadata"][0]["pair1_id"] == "B__C"
    assert built["metadata"][0]["source_record_id_1"] == "src1"
    assert built["metadata"][0]["orientation"] == "pair1_minus_pair2"
    assert built["metadata"][1]["orientation"] == "pair2_minus_pair1"


@pytest.mark.parametrize("bad", [np.nan, np.inf, -np.inf, "bad", None])
def test_pairwise_rejects_invalid_feature_values_with_context(bad):
    from ml.data.pairwise import build_pairwise

    X = np.ones((2, 2), dtype=object)
    X[0, 1] = bad
    with pytest.raises(ValueError, match="indication=NSCLC.*pair_id=A__B"):
        build_pairwise(X, [0, 1], ["A__B", "C__D"], indications=["NSCLC", "NSCLC"])


def test_pairwise_rejects_same_pair_repetition_and_cross_indication_only():
    from ml.data.pairwise import build_pairwise

    with pytest.raises(ValueError, match="duplicate canonical pair"):
        build_pairwise(np.ones((2, 2)), [0, 1], ["A__B", "B__A"], indications=["HCC", "HCC"])
    built = build_pairwise(np.ones((2, 2)), [0, 1], ["A__B", "C__D"], indications=["HCC", "NSCLC"])
    assert built["n_pairs"] == 0


def test_pairwise_rejects_incorrect_canonical_feature_order():
    from ml.data.pairwise import build_pairwise
    from feature_engineering.feature_schema import FEATURE_ORDER

    with pytest.raises(ValueError, match="incorrect feature order"):
        build_pairwise(np.ones((2, 11)), [0, 1], ["A__B", "C__D"],
                       indications=["NSCLC", "NSCLC"], feature_names=FEATURE_ORDER[::-1])


def test_pilot_excludes_incomplete_indications_and_pdac_store():
    from ml.evaluation.pilot import SCOPE_STORES, assemble, grouped_evaluation_folds
    from feature_engineering.feature_schema import FEATURE_ORDER

    hnscc_path = SCOPE_STORES["in-scope:HNSCC"][1]
    hcc_path = SCOPE_STORES["in-scope:liver-HCC"][1]
    nsclc_path = SCOPE_STORES["in-scope:NSCLC"][1]
    pdac_path = SCOPE_STORES["in-scope:pancreatic"][1]
    hcc = _mkstore("H__I", "J__K")["dummy"]
    hnscc = _mkstore("A__B")["dummy"]
    hnscc["A__B"]["features"]["safety_score"] = float("nan")
    nsclc_pairs = [f"N{i}__T{i}" for i in range(8)]
    nsclc = _mkstore(*nsclc_pairs)["dummy"]
    rows = [_mkrow("A", "B", "in-scope:HNSCC", 1),
            _mkrow("H", "I", "in-scope:liver-HCC", 2),
            _mkrow("J", "K", "in-scope:liver-HCC", 2)]
    rows += [_mkrow(f"N{i}", f"T{i}", "in-scope:NSCLC", rank)
             for i, rank in enumerate([0, 0, 1, 1, 1, 1, 2, 2])]
    rows += [_mkrow("P", "Q", "in-scope:pancreatic", 0)]
    out = assemble(rows, {hnscc_path: hnscc, hcc_path: hcc,
                          nsclc_path: nsclc, pdac_path: {}})
    assert len(out["attached"]) == 10  # HCC 2 + NSCLC 8; HNSCC and PDAC excluded
    assert len(out["incomplete"]) == 2
    hnscc_bad = next(r for r in out["incomplete"] if r["indication_scope"] == "in-scope:HNSCC")
    assert hnscc_bad["reason"] == "features_incomplete"
    assert "safety_score" in hnscc_bad["missing_features"]
    assert next(r for r in out["incomplete"] if r["indication_scope"] == "in-scope:pancreatic")["reason"] == "feature_store_unavailable"
    assert len(out["comparisons"]) == 20  # NSCLC only; HCC representatives are tied at rank 2
    folds = grouped_evaluation_folds(out["attached"], n_splits=4)
    assert {f["indication"] for f in folds} == {"HCC", "NSCLC"}
    assert not [c for c in out["comparisons"] if c["indication"] == "HCC"]
    assert next(f for f in folds if f["indication"] == "HCC")["status"] == "not_estimable"
    ids = [c["comparison_id"] for f in folds for c in f["test_comparisons"]]
    assert len(ids) == len(set(ids))
    for fold in folds:
        assert set(fold["train_pair_ids"]).isdisjoint(fold["test_pair_ids"])


def test_conflicting_pair_is_excluded_from_fold_groups():
    from ml.evaluation.pilot import SCOPE_STORES, assemble, grouped_evaluation_folds

    path = SCOPE_STORES["in-scope:NSCLC"][1]
    store = _mkstore("A__B", "C__D", "E__F", "G__H")["dummy"]
    rows = [_mkrow("A", "B", "in-scope:NSCLC", 1),
            _mkrow("B", "A", "in-scope:NSCLC", 4),
            _mkrow("C", "D", "in-scope:NSCLC", 0),
            _mkrow("E", "F", "in-scope:NSCLC", 2),
            _mkrow("G", "H", "in-scope:NSCLC", 3)]
    out = assemble(rows, {path: store})
    assert len(out["attached"]) == 4
    assert len(out["label_conflicts"]) == 1
    folds = grouped_evaluation_folds(out["attached"], n_splits=3)
    assert all("A__B" not in fold["train_pair_ids"] + fold["test_pair_ids"] for fold in folds)


def test_clinical_stage_and_program_outcome_are_separate():
    from ml.data.clinical_stages import development_status, stage_to_rank

    assert development_status("Phase 3 discontinued (futility)") == "discontinued"
    with pytest.raises(ValueError, match="provide development stage and discontinuation"):
        stage_to_rank("Phase 3 discontinued (futility)")
    assert stage_to_rank("Phase 3") == 1
    assert development_status("Phase 3 active, recruiting") == "active"
    assert stage_to_rank("Phase 3 active, recruiting") == 1
    assert stage_to_rank("Phase Ib/II") == 2
