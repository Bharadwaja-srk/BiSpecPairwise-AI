from ml.evaluation.pilot import main


def test_pilot_main_reports_assembly_without_current_metrics():
    report = main()

    assert report["report_type"] == "current_assembly_only"
    assert report["eligible_rows"] == 18
    assert report["representative_rows"] == 14
    assert report["complete_feature_attachments"] == 10
    assert report["incomplete_feature_attachments"] == 4
    assert report["valid_comparisons"] == 14
    assert report["evaluation"] == {
        "status": "not_performed",
        "model_fitted": False,
        "metrics_calculated": False,
        "reason": "this command assembles current labels/features and fold feasibility only",
    }

    expected = {
        "NSCLC": (10, 8, 8, 0, 14),
        "PDAC": (2, 2, 0, 2, 0),
        "HNSCC": (4, 2, 0, 2, 0),
        "HCC": (2, 2, 2, 0, 0),
    }
    for indication, counts in expected.items():
        details = report["indications"][indication]
        assert (
            details["eligible_label_rows"],
            details["representative_target_pairs"],
            details["complete_feature_attachments"],
            details["incomplete_feature_attachments"],
            details["valid_unequal_rank_comparisons"],
        ) == counts

    assert report["indications"]["PDAC"]["missing_features_by_indication"]["safety_score"] == 2
    assert report["indications"]["HNSCC"]["missing_features_by_indication"] == {"safety_score": 2}
    assert report["indications"]["NSCLC"]["grouped_fold_feasibility"]["status"] == "feasible_for_fold_plan_only"
    assert report["indications"]["NSCLC"]["conflicting_label_pairs"] == 1
    assert report["label_conflicts"][0]["pair"] == "CTLA4__PDCD1"
    assert report["indications"]["HCC"]["grouped_fold_feasibility"]["status"] == "not_estimable"


def test_historical_metrics_are_separate_and_not_marked_current():
    report = main()
    historical = report["historical_evaluation"]

    assert historical["source_report"] == "docs/pilot_v3_lopo.json"
    assert historical["report_origin_commit"] == "bf64b67"
    assert historical["evaluator_source_commit"] == "44a5c56"
    assert historical["status"] == "historical_record_not_reproduced"
    assert historical["metrics_are_current"] is False
    assert historical["recorded_metrics"]["pairwise_xgb"]["mean_concordance"] == 0.8229166666666666
