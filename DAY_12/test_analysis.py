import numpy as np
import pandas as pd
import pytest
from generate_data import generate_dataset
from preprocessing import preprocess_data
from clustering import evaluate_clusters
from security_audit import audit_project
@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "appointment_frequency": [2, 3, 8, 9, 14, 15, 4, 10, 12, 6],
        "waiting_time": [10, 12, 25, 28, 45, 48, 15, 30, 40, 20],
        "consultation_duration": [15, 16, 25, 27, 40, 42, 18, 30, 35, 22],
        "missed_appointments": [0, 0, 1, 2, 3, 4, 0, 1, 3, 1]
    })
def test_dataset_generation():
    data = generate_dataset()
    assert len(data) == 1000
    assert data["patient_id"].is_unique
def test_preprocessing(sample_data):
    scaled, scaler = preprocess_data(sample_data)
    assert scaled.shape == (10, 4)
    assert np.isfinite(scaled).all()
def test_empty_data():
    with pytest.raises(ValueError):
        preprocess_data(pd.DataFrame())
def test_missing_column(sample_data):
    with pytest.raises(ValueError):
        preprocess_data(sample_data.drop(columns=["waiting_time"]))
def test_negative_value(sample_data):
    sample_data.loc[0, "waiting_time"] = -5
    with pytest.raises(ValueError):
        preprocess_data(sample_data)
def test_clustering(sample_data):
    scaled, _ = preprocess_data(sample_data)
    results, models = evaluate_clusters(
        scaled,
        min_clusters=2,
        max_clusters=3
    )
    assert len(results) == 2
    assert results["silhouette_score"].between(-1, 1).all()
    assert set(models) == {2, 3}
def test_invalid_cluster_range(sample_data):
    scaled, _ = preprocess_data(sample_data)
    with pytest.raises(ValueError):
        evaluate_clusters(scaled, min_clusters=1, max_clusters=3)
def test_security_detects_eval(tmp_path):
    (tmp_path / "unsafe.py").write_text(
        "x = eval('2 + 2')",
        encoding="utf-8"
    )
    findings = audit_project(tmp_path)
    assert any("eval" in item for item in findings)
def test_security_detects_secret(tmp_path):
    (tmp_path / "settings.py").write_text(
        "api_key = 'example-secret-value'",
        encoding="utf-8"
    )
    findings = audit_project(tmp_path)
    assert any("secret" in item.lower() for item in findings)
