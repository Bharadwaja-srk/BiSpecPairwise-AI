"""Read-only dataset-metadata API tests; AnnData values are never loaded."""

from __future__ import annotations

import builtins
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.api.routes.datasets import dataset_metadata as get_dataset_metadata_route  # noqa: E402
from app.api.routes.datasets import dataset_samples as get_dataset_samples_route  # noqa: E402
from app.services import dataset_metadata  # noqa: E402


@pytest.fixture
def local_dataset_metadata(monkeypatch, tmp_path):
    """Provide metadata and file-presence fixtures without real matrices."""
    monkeypatch.setattr(dataset_metadata, "PROJECT_ROOT", tmp_path)
    metadata_by_indication = {
        "PDAC": {"selected_cell_count": 200, "hvgs_preserved": 20, "n_samples_selected": 3},
        "NSCLC": {"output": {"n_obs": 120}},
        "HNSCC": {"output": {"n_obs": 90}},
        "HCC": {"counts": {"retained_cells_for_pca": 75, "pca_components": 5}},
    }
    for indication, metadata in metadata_by_indication.items():
        config = dataset_metadata.DATASETS[indication]
        dataset_path = tmp_path / config["dataset_file"]
        metadata_path = tmp_path / config["metadata_file"]
        dataset_path.parent.mkdir(parents=True, exist_ok=True)
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        dataset_path.touch()
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    return tmp_path


def _write_pdac_pca_fixture(tmp_path: Path, *, embedding_shape=(200000, 50)) -> tuple[Path, str]:
    import h5py

    input_relative = "data/processed/experiments/pdac_200k.h5ad"
    input_path = tmp_path / input_relative
    input_path.parent.mkdir(parents=True, exist_ok=True)
    input_path.write_bytes(b"active PDAC checkpoint test fixture")

    output_relative = dataset_metadata.PDAC_PCA_OUTPUT
    output_path = tmp_path / output_relative
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(output_path, "w") as output:
        embedding = output.create_group("obsm")
        embedding.create_dataset(
            "X_pca", shape=embedding_shape, dtype="float32",
            chunks=(min(1000, embedding_shape[0]), embedding_shape[1]), fillvalue=0,
        )
        pca = output.create_group("uns").create_group("pca")
        pca.create_dataset("variance", data=[1.0] * 50)
        pca.create_dataset("variance_ratio", data=[0.01] * 50)

    def sha256(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    report = {
        "status": "success",
        "experiment": dataset_metadata.PDAC_PCA_EXPERIMENT,
        "timestamp_utc": "2026-12-01T17:52:23.998663+00:00",
        "input_path": dataset_metadata.PDAC_PCA_INPUT_REMOTE_PATH,
        "output_path": dataset_metadata.PDAC_PCA_OUTPUT_REMOTE_PATH,
        "input_sha256": sha256(input_path),
        "output_sha256": sha256(output_path),
        "input_dimensions": [200000, 2000],
        "output_dimensions": [200000, 50],
        "biological_samples": 27,
        "hvg_count": 2000,
        "pca": {"n_components": 50, "variance_ratio_sum": 0.5},
        "validation": {field: True for field in dataset_metadata.PDAC_PCA_VALIDATION_FIELDS},
    }
    report_path = tmp_path / dataset_metadata.PDAC_PCA_REPORT
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report), encoding="utf-8")
    return tmp_path, input_relative


@pytest.fixture
def pdac_pca_endpoint_fixture(local_dataset_metadata):
    """Provide a temp metadata root plus validated PDAC PCA artifacts."""
    _write_pdac_pca_fixture(local_dataset_metadata)
    dataset_metadata._validate_pdac_pca_artifacts_cached.cache_clear()
    return local_dataset_metadata


@pytest.mark.parametrize(
    ("indication", "dataset_id"),
    [("NSCLC", "GSE131907"), ("PDAC", "GSE205013"),
     ("HNSCC", "GSE164690"), ("HCC", "GSE156625")],
)
def test_metadata_endpoint_returns_the_selected_indication(indication, dataset_id):
    body = get_dataset_metadata_route(indication)
    assert body["indication"] == indication
    assert body["dataset_id"] == dataset_id
    assert body["dataset_file"]
    assert isinstance(body["metrics"], dict)


def test_dataset_metrics_are_indication_specific_and_pdac_values_do_not_leak(local_dataset_metadata):
    pdac = get_dataset_metadata_route("PDAC")
    nsclc = get_dataset_metadata_route("NSCLC")
    hnscc = get_dataset_metadata_route("HNSCC")
    hcc = get_dataset_metadata_route("HCC")

    assert pdac["metrics"]["cell_count"] == 200
    assert pdac["metrics"]["sample_count"] == 3
    assert pdac["processing_stages"]["pca"] == "pending"
    assert pdac["processing_stages"]["clustering"] == "pending"
    assert dataset_metadata.PDAC_PCA_REPORT in pdac["processing_status_source"]
    assert dataset_metadata.PDAC_PCA_OUTPUT in pdac["processing_status_source"]
    assert nsclc["metrics"]["cell_count"] == 120
    assert nsclc["metrics"]["cell_count"] != pdac["metrics"]["cell_count"]
    assert hnscc["metrics"]["cell_count"] == 90
    assert hcc["metrics"]["cell_count"] == 75
    assert hcc["metrics"]["pca_components"] == 5


def test_pdac_dataset_and_feature_readiness_are_reported_independently(local_dataset_metadata):
    body = get_dataset_metadata_route("PDAC")
    readiness = body["preprocessing_readiness"]
    assert body["dataset_available"] is True
    assert body["feature_store"]["available"] is False
    assert readiness["status"] == "incomplete"
    assert readiness["source_matrix"]["complete_sample_triplets"] == 27
    assert readiness["target_genes"]["source_feature_symbol_coverage"] == 64
    assert readiness["target_genes"]["current_2000_hvg_checkpoint_retained"] == 22
    assert readiness["target_genes"]["pdac_clinical_targets_in_current_hvg"] == 1
    assert readiness["sample_metadata"]["status"] == "missing_local_manifest"
    assert readiness["cell_annotations"]["status"] == "review_required"
    assert readiness["normal_reference"]["safety_score_status"] == "unavailable"
    assert readiness["feature_store"]["code"] == "feature_store_unavailable"


def test_incomplete_feature_store_is_not_reported_as_complete(local_dataset_metadata):
    body = get_dataset_metadata_route("HNSCC")
    assert body["status"] == "available"
    assert body["feature_store"]["status"] == "incomplete"
    assert body["feature_store"]["missing_features"] == ["safety_score"]


def test_missing_metadata_is_reported_without_fabricated_metrics(local_dataset_metadata):
    (local_dataset_metadata / dataset_metadata.DATASETS["NSCLC"]["metadata_file"]).unlink()
    body = get_dataset_metadata_route("NSCLC")
    assert body["dataset_available"] is True
    assert body["metadata_available"] is False
    assert body["status"] == "incomplete"
    assert body["metadata_source"] is None
    assert body["metrics"] == {}
    assert body["processing_stages"] == {}


def test_pdac_pca_completion_is_based_on_the_validated_separate_artifact(tmp_path):
    root, active_checkpoint = _write_pdac_pca_fixture(tmp_path)

    stages = dataset_metadata._processing_stages(
        "PDAC", {"hvgs_preserved": 2000},
        project_root=root, active_checkpoint=active_checkpoint,
    )

    assert stages["hvg_selection"] == "completed"
    assert stages["pca"] == "completed"
    assert stages["clustering"] == "pending"


@pytest.mark.parametrize("missing", ["report", "input", "output"])
def test_pdac_pca_remains_pending_when_any_required_artifact_is_missing(tmp_path, missing):
    root, active_checkpoint = _write_pdac_pca_fixture(tmp_path)
    paths = {
        "report": root / dataset_metadata.PDAC_PCA_REPORT,
        "input": root / active_checkpoint,
        "output": root / dataset_metadata.PDAC_PCA_OUTPUT,
    }
    paths[missing].unlink()

    stages = dataset_metadata._processing_stages(
        "PDAC", {"hvgs_preserved": 2000},
        project_root=root, active_checkpoint=active_checkpoint,
    )
    assert stages["pca"] == "pending"
    assert stages["clustering"] == "pending"


@pytest.mark.parametrize("artifact", ["input", "output"])
def test_pdac_pca_remains_pending_when_artifact_hash_does_not_match_report(tmp_path, artifact):
    root, active_checkpoint = _write_pdac_pca_fixture(tmp_path)
    path = root / (active_checkpoint if artifact == "input" else dataset_metadata.PDAC_PCA_OUTPUT)
    with path.open("ab") as handle:
        handle.write(b"hash mismatch")

    stages = dataset_metadata._processing_stages(
        "PDAC", {"hvgs_preserved": 2000},
        project_root=root, active_checkpoint=active_checkpoint,
    )
    assert stages["pca"] == "pending"


@pytest.mark.parametrize("association_field,value", [
    ("experiment", "HCC_200K_PCA"),
    ("input_path", "/content/drive/MyDrive/hcc_200k.h5ad"),
    ("output_path", "/content/drive/MyDrive/BSPAI/output/hcc_pca.h5ad"),
])
def test_pdac_pca_remains_pending_when_report_dataset_or_experiment_is_wrong(tmp_path, association_field, value):
    root, active_checkpoint = _write_pdac_pca_fixture(tmp_path)
    report_path = root / dataset_metadata.PDAC_PCA_REPORT
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report[association_field] = value
    report_path.write_text(json.dumps(report), encoding="utf-8")

    stages = dataset_metadata._processing_stages(
        "PDAC", {"hvgs_preserved": 2000},
        project_root=root, active_checkpoint=active_checkpoint,
    )
    assert stages["pca"] == "pending"


def test_pdac_pca_remains_pending_when_report_or_h5ad_dimensions_are_invalid(tmp_path):
    root, active_checkpoint = _write_pdac_pca_fixture(tmp_path, embedding_shape=(199999, 50))

    stages = dataset_metadata._processing_stages(
        "PDAC", {"hvgs_preserved": 2000},
        project_root=root, active_checkpoint=active_checkpoint,
    )
    assert stages["pca"] == "pending"

    report_path = root / dataset_metadata.PDAC_PCA_REPORT
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["output_dimensions"] = [199999, 50]
    report_path.write_text(json.dumps(report), encoding="utf-8")
    stages = dataset_metadata._processing_stages(
        "PDAC", {"hvgs_preserved": 2000},
        project_root=root, active_checkpoint=active_checkpoint,
    )
    assert stages["pca"] == "pending"


def test_pdac_pca_remains_pending_when_a_validation_check_failed(tmp_path):
    root, active_checkpoint = _write_pdac_pca_fixture(tmp_path)
    report_path = root / dataset_metadata.PDAC_PCA_REPORT
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["validation"]["pca_finite"] = False
    report_path.write_text(json.dumps(report), encoding="utf-8")

    stages = dataset_metadata._processing_stages(
        "PDAC", {"hvgs_preserved": 2000},
        project_root=root, active_checkpoint=active_checkpoint,
    )
    assert stages["pca"] == "pending"


def test_endpoint_inspects_h5ad_in_bounded_chunks_without_loading_anndata_or_scanpy(
    monkeypatch, pdac_pca_endpoint_fixture,
):
    import h5py

    original_import = builtins.__import__
    original_getitem = h5py.Dataset.__getitem__

    def guarded_import(name, *args, **kwargs):
        if name.split(".", 1)[0] in {"anndata", "scanpy"}:
            raise AssertionError("dataset metadata endpoint must not import AnnData or Scanpy")
        return original_import(name, *args, **kwargs)

    def guarded_dataset_read(self, key):
        if self.name == "/obsm/X_pca":
            assert isinstance(key, tuple) and isinstance(key[0], slice)
            assert key[0].stop - key[0].start <= 8192
        return original_getitem(self, key)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    monkeypatch.setattr(h5py.Dataset, "__getitem__", guarded_dataset_read)
    dataset_metadata._validate_pdac_pca_artifacts_cached.cache_clear()
    body = get_dataset_metadata_route("PDAC")
    assert body["indication"] == "PDAC"
    assert body["processing_stages"]["pca"] == "completed"


def test_unknown_indication_is_rejected():
    with pytest.raises(HTTPException) as error:
        get_dataset_metadata_route("UNKNOWN")
    assert error.value.status_code == 422


class _Series:
    def __init__(self, values):
        self.values = values

    def tolist(self):
        return list(self.values)


class _Obs:
    def __init__(self, columns):
        self.columns = list(columns)
        self.columns_map = columns

    def __getitem__(self, name):
        return _Series(self.columns_map[name])


class _FakeAnnData:
    def __init__(self, obs):
        self.obs = obs
        self.file = self
        self.closed = False

    def close(self):
        self.closed = True


def _install_fake_anndata(monkeypatch, obs, *, expected_path=None):
    import types

    fake = _FakeAnnData(obs)
    module = types.SimpleNamespace()

    def read_h5ad(path, *, backed):
        assert backed == "r"
        if expected_path is not None:
            assert path == expected_path
        return fake

    module.read_h5ad = read_h5ad
    monkeypatch.setitem(sys.modules, "anndata", module)
    return fake


@pytest.mark.parametrize(
    ("indication", "identifier_column", "metadata_column", "identifier_label", "metadata_label"),
    [
        ("NSCLC", "Sample", "Sample_Origin", "Sample ID", "Sample origin"),
        ("HCC", "patient_tumorsection", "patientno", "Specimen ID", "Patient/group label"),
    ],
)
def test_sample_metadata_is_distinct_and_reads_only_backed_obs(
    monkeypatch, tmp_path, indication, identifier_column, metadata_column,
    identifier_label, metadata_label,
):
    config = dataset_metadata.SAMPLE_METADATA_CONFIG[indication]
    expected_path = tmp_path / config["dataset_file"]
    expected_path.parent.mkdir(parents=True)
    expected_path.touch()
    monkeypatch.setattr(dataset_metadata, "PROJECT_ROOT", tmp_path)
    fake = _install_fake_anndata(
        monkeypatch,
        _Obs({identifier_column: ["A", "A", "B"], metadata_column: ["value-1", "value-1", "value-2"]}),
        expected_path=expected_path,
    )

    result = get_dataset_samples_route(indication)

    assert [item["identifier"] for item in result["records"]] == ["A", "B"]
    assert result["record_count"] == 2
    assert result["identifier_label"] == identifier_label
    assert result["metadata_label"] == metadata_label
    assert result["status"] == "complete"
    assert fake.closed is True
    if indication == "HCC":
        assert result["unique_patient_count"] == 2
    else:
        assert result["unique_patient_count"] is None


def test_sample_metadata_preserves_hcc_specimens_and_source_patient_group_labels(monkeypatch, tmp_path):
    config = dataset_metadata.SAMPLE_METADATA_CONFIG["HCC"]
    path = tmp_path / config["dataset_file"]
    path.parent.mkdir(parents=True)
    path.touch()
    monkeypatch.setattr(dataset_metadata, "PROJECT_ROOT", tmp_path)
    _install_fake_anndata(monkeypatch, _Obs({
        "patient_tumorsection": ["specimen-1", "specimen-1", "specimen-2"],
        "patientno": ["P1", "P1", "P1"],
        "patient_id": ["library-1", "library-2", "library-3"],
    }))

    result = get_dataset_samples_route("HCC")

    assert result["record_count"] == 2
    assert result["unique_patient_count"] == 1
    assert result["records"] == [
        {"identifier": "specimen-1", "metadata": "P1"},
        {"identifier": "specimen-2", "metadata": "P1"},
    ]


def test_hcc_patient_group_count_uses_patientno_not_library_ids(monkeypatch, tmp_path):
    config = dataset_metadata.SAMPLE_METADATA_CONFIG["HCC"]
    path = tmp_path / config["dataset_file"]
    path.parent.mkdir(parents=True)
    path.touch()
    monkeypatch.setattr(dataset_metadata, "PROJECT_ROOT", tmp_path)
    _install_fake_anndata(monkeypatch, _Obs({
        "patient_tumorsection": ["P1_N", "P1_T1", "P2_T1"],
        "patientno": ["P1", "P1", "P2"],
        "patient_id": ["library-1", "library-2", "library-3"],
    }))

    result = get_dataset_samples_route("HCC")

    assert result["unique_patient_count"] == 2
    assert result["records"] == [
        {"identifier": "P1_N", "metadata": "P1"},
        {"identifier": "P1_T1", "metadata": "P1"},
        {"identifier": "P2_T1", "metadata": "P2"},
    ]


def test_sample_metadata_reports_missing_identifiers_and_metadata(monkeypatch, tmp_path):
    config = dataset_metadata.SAMPLE_METADATA_CONFIG["NSCLC"]
    path = tmp_path / config["dataset_file"]
    path.parent.mkdir(parents=True)
    path.touch()
    monkeypatch.setattr(dataset_metadata, "PROJECT_ROOT", tmp_path)
    _install_fake_anndata(monkeypatch, _Obs({
        "Sample": ["sample-1", "sample-1", float("nan")],
        "Sample_Origin": ["origin", float("nan"), "orphan"],
    }))

    result = get_dataset_samples_route("NSCLC")

    assert result["records"] == [{"identifier": "sample-1", "metadata": "origin"}]
    assert result["missing_identifier_rows"] == 1
    assert result["missing_metadata_count"] == 1
    assert result["status"] == "incomplete"


@pytest.mark.parametrize("problem", ["missing_file", "missing_column", "conflicting_values"])
def test_sample_metadata_fails_safely_for_invalid_source(monkeypatch, tmp_path, problem):
    config = dataset_metadata.SAMPLE_METADATA_CONFIG["NSCLC"]
    path = tmp_path / config["dataset_file"]
    if problem != "missing_file":
        path.parent.mkdir(parents=True)
        path.touch()
        obs = _Obs({"Sample": ["sample-1"], "Sample_Origin": ["origin"]})
        if problem == "missing_column":
            obs = _Obs({"Sample": ["sample-1"]})
        elif problem == "conflicting_values":
            obs = _Obs({"Sample": ["sample-1", "sample-1"], "Sample_Origin": ["origin-1", "origin-2"]})
        _install_fake_anndata(monkeypatch, obs)
    monkeypatch.setattr(dataset_metadata, "PROJECT_ROOT", tmp_path)

    with pytest.raises(HTTPException) as error:
        get_dataset_samples_route("NSCLC")
    assert error.value.status_code in (409, 503)


def test_pdac_sample_metadata_remains_unavailable():
    with pytest.raises(HTTPException) as error:
        get_dataset_samples_route("PDAC")
    assert error.value.status_code == 404


def test_lfs_pointer_preserves_recorded_counts_without_claiming_checkpoint_is_available(local_dataset_metadata):
    path = local_dataset_metadata / dataset_metadata.DATASETS["PDAC"]["dataset_file"]
    path.write_text("version https://git-lfs.github.com/spec/v1\noid sha256:" + "0" * 64 + "\nsize 123\n")
    body = get_dataset_metadata_route("PDAC")

    assert body["dataset_file_status"] == "lfs_pointer"
    assert body["dataset_available"] is False
    assert body["metadata_available"] is True
    assert body["metrics"]["cell_count"] == 200
    assert body["preprocessing_readiness"]["source_matrix"]["active_hvg_checkpoint_available"] is False


def test_pdac_feature_blockers_follow_verified_sample_classification():
    metadata = json.loads((Path(__file__).resolve().parents[2] / "data/pdac_200k_report.json").read_text())
    ready = dataset_metadata._pdac_preprocessing_readiness(metadata)
    assert ready["sample_metadata"]["sample_ids_classified_locally"] == 27
    feature = ready["feature_readiness"]["double_positive"]
    assert set(feature["missing_inputs"]) == {"verified cell-population annotations", "enforced cohort selection policy"}
    assert feature["status"] == "unavailable"

    metadata.pop("geo_sample_classification")
    missing = dataset_metadata._pdac_preprocessing_readiness(metadata)
    assert "validated sample manifest" in missing["feature_readiness"]["double_positive"]["missing_inputs"]
