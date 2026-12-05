import math

import numpy as np
import pandas as pd
import pytest

from feature_engineering.hcc_v2_pipeline import (
    CLUSTER_LINEAGES,
    log_normalize_counts,
    mean_patient_features,
    mean_patient_safety,
    validate_patient_tissue_metadata,
)
from feature_engineering.feature_schema import FEATURE_ORDER


def test_log_normalize_counts_is_total_10000_then_natural_log1p():
    counts = np.array([[1, 3], [2, 6]], dtype=np.int32)
    totals = counts.sum(axis=1)
    actual = log_normalize_counts(counts, totals)
    expected = np.log1p(counts * (10_000 / totals[:, None]))
    np.testing.assert_allclose(actual, expected, rtol=0, atol=0)
    assert np.isfinite(actual).all()


@pytest.mark.parametrize(
    "counts,totals",
    [([[1]], [0]), ([[1], [2]], [3]), ([[-1]], [1]), ([[float("nan")]], [1])],
)
def test_log_normalize_counts_rejects_invalid_inputs(counts, totals):
    with pytest.raises(ValueError):
        log_normalize_counts(np.asarray(counts), np.asarray(totals))


def test_patient_masks_separate_matched_adjacent_from_hn1_healthy_donor():
    rows = []
    for i in range(1, 15):
        patient = f"P{i}"
        rows.extend([
            {"patientno": patient, "patient_tumorsection": f"{patient}_T1",
             "patient_id": str(2 * i), "NormalvsTumor": "T"},
            {"patientno": patient, "patient_tumorsection": f"{patient}_N",
             "patient_id": str(2 * i + 1), "NormalvsTumor": "N"},
        ])
    rows.append({"patientno": "HN1", "patient_tumorsection": "HN1",
                 "patient_id": "29", "NormalvsTumor": "N"})
    obs = pd.DataFrame(rows)
    patients, tumor, adjacent = validate_patient_tissue_metadata(obs)
    assert len(patients) == 14
    assert int(tumor.sum()) == 14
    assert int(adjacent.sum()) == 14
    assert not (tumor & adjacent).any()
    assert not (tumor[-1] or adjacent[-1])


def test_patient_masks_fail_when_a_patient_lacks_a_tissue_group():
    rows = []
    for i in range(1, 15):
        patient = f"P{i}"
        rows.append({"patientno": patient, "patient_tumorsection": f"{patient}_T1",
                     "patient_id": str(i), "NormalvsTumor": "T"})
        if i != 14:
            rows.append({"patientno": patient, "patient_tumorsection": f"{patient}_N",
                         "patient_id": str(20 + i), "NormalvsTumor": "N"})
    with pytest.raises(ValueError, match="lacks a tumor or adjacent-normal"):
        validate_patient_tissue_metadata(pd.DataFrame(rows))


def test_patient_feature_aggregation_is_equal_weight_and_does_not_impute():
    rows = [
        {"features": {name: 1.0 for name in FEATURE_ORDER}},
        {"features": {name: 3.0 for name in FEATURE_ORDER}},
    ]
    assert set(mean_patient_features(rows).values()) == {2.0}
    rows[1]["features"]["safety_score"] = float("nan")
    result = mean_patient_features(rows)
    assert math.isnan(result["safety_score"])
    assert result["double_positive"] == 2.0


def test_patient_safety_aggregation_keeps_all_matched_patients_and_never_imputes():
    assert mean_patient_safety([{"safety_score": 1.0}, {"safety_score": 3.0}]) == 2.0
    assert math.isnan(mean_patient_safety([{"safety_score": 1.0}, {"safety_score": float("nan")}]))


def test_published_louvain_map_covers_all_29_source_clusters():
    assert set(CLUSTER_LINEAGES) == set(range(29))
    assert all(isinstance(lineage, str) and lineage for lineage in CLUSTER_LINEAGES.values())
