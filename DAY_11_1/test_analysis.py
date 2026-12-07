import pandas as pd
import pytest
from generate_data import generate_dataset
from feature_engineering import engineer_features
from model_analysis import compare_models
from security_audit import audit_project
@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "appointment_date": pd.date_range(
            "2025-01-01", periods=200, freq="D"
        ),
        "waiting_time": [20.0] * 200,
        "consultation_time": [30.0] * 200,
        "doctor_experience": [10] * 200,
        "appointment_type": ["Routine"] * 200,
        "department": ["Cardiology"] * 200,
        "patient_satisfaction": [8.0] * 200
    })


def test_dataset_generation():
    data = generate_dataset()

    assert len(data) == 2000
    assert "patient_satisfaction" in data.columns
    assert data["appointment_id"].is_unique


def test_feature_engineering(sample_data):
    result = engineer_features(sample_data)

    assert "wait_consult_ratio" in result.columns
    assert "appointment_weekday" in result.columns
    assert "is_weekend" in result.columns
    assert "experience_squared" in result.columns

    assert result["wait_consult_ratio"].iloc[0] == pytest.approx(20 / 30)


def test_empty_dataset():
    with pytest.raises(ValueError):
        engineer_features(pd.DataFrame())


def test_missing_column(sample_data):
    sample_data = sample_data.drop(columns=["waiting_time"])

    with pytest.raises(ValueError):
        engineer_features(sample_data)


def test_zero_consultation_time(sample_data):
    sample_data.loc[0, "consultation_time"] = 0

    with pytest.raises(ValueError):
        engineer_features(sample_data)


def test_negative_waiting_time(sample_data):
    sample_data.loc[0, "waiting_time"] = -5

    with pytest.raises(ValueError):
        engineer_features(sample_data)


def test_model_comparison(sample_data, tmp_path):
    import model_analysis

    model_analysis.BASE_DIR = tmp_path

    results = compare_models(sample_data)

    assert len(results) == 2
    assert results["r_squared"].notna().all()
    assert (tmp_path / "results" / "model_comparison.csv").is_file()


def test_security_audit_detects_unsafe_code(tmp_path):
    unsafe_file = tmp_path / "unsafe.py"
    unsafe_file.write_text(
        "result = eval('2 + 2')\n",
        encoding="utf-8"
    )

    findings = audit_project(tmp_path)

    assert any("eval" in finding for finding in findings)


def test_security_audit_detects_secret(tmp_path):
    secret_file = tmp_path / "settings.py"
    secret_file.write_text(
        "api_key = 'example-secret-value'\n",
        encoding="utf-8"
    )

    findings = audit_project(tmp_path)

    assert any("secret" in finding.lower() for finding in findings)
