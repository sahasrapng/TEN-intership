
import json

from src.pipeline import run_pipeline


def test_complete_pipeline(tmp_path):
    config = {
        "record_count": 1000,
        "random_seed": 42,
        "missing_value_percentage": 8,
        "duplicate_percentage": 3,
        "outlier_percentage": 2,
        "fill_strategy": "both",
        "output_file": str(tmp_path / "cleaned.csv"),
        "dirty_file": str(tmp_path / "dirty.csv"),
        "performance_file": str(tmp_path / "performance.json"),
        "statistics_file": str(tmp_path / "statistics.json")
    }

    result = run_pipeline(config)

    assert result["records_generated"] == 1000
    assert result["records_after_cleaning"] <= 1000
    assert result["execution_time_seconds"] >= 0

    assert (tmp_path / "cleaned.csv").exists()
    assert (tmp_path / "dirty.csv").exists()
    assert (tmp_path / "performance.json").exists()
    assert (tmp_path / "statistics.json").exists()

    with open(tmp_path / "statistics.json") as file:
        report = json.load(file)

    assert "before_cleaning" in report
    assert "after_cleaning" in report
