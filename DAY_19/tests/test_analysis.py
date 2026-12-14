import numpy as np
import pandas as pd
import pytest
from analysis import (
    validate_data,
    create_scatter_plots,
    create_boxplots,
    calculate_skewness,
    run_anova,
    run_analysis
)
@pytest.fixture
def sample_data():
    rng = np.random.default_rng(42)
    count = 120
    zones = np.array(["North", "South", "East", "West"] * 30)
    return pd.DataFrame({
        "order_id": range(1, count + 1),
        "delivery_zone": zones,
        "distance_km": rng.uniform(1, 20, count),
        "order_value": rng.gamma(3, 100, count),
        "delivery_time": rng.uniform(15, 60, count),
        "restaurant_rating": rng.uniform(2, 5, count),
        "payment_method": rng.choice(
            ["UPI", "Card", "Cash", "Wallet"], count
        )
    })
@pytest.fixture
def test_config():
    return {
        "record_count": 120,
        "random_seed": 42,
        "input_file": "data/test.csv",
        "output_dir": "output",
        "plots_dir": "plots",
        "significance_level": 0.05
    }
def test_valid_data(sample_data):
    validate_data(sample_data)
def test_empty_data():
    with pytest.raises(ValueError):
        validate_data(pd.DataFrame())
def test_missing_column(sample_data):
    sample_data = sample_data.drop(columns=["delivery_time"])
    with pytest.raises(ValueError):
        validate_data(sample_data)
def test_negative_distance(sample_data):
    sample_data.loc[0, "distance_km"] = -1
    with pytest.raises(ValueError):
        validate_data(sample_data)
def test_negative_order_value(sample_data):
    sample_data.loc[0, "order_value"] = -10
    with pytest.raises(ValueError):
        validate_data(sample_data)
def test_invalid_numeric_value(sample_data):
    sample_data.loc[0, "delivery_time"] = np.nan
    with pytest.raises(ValueError):
        validate_data(sample_data)
def test_scatter_plots(sample_data, tmp_path):
    create_scatter_plots(sample_data, tmp_path)
    assert (tmp_path / "distance_vs_delivery.png").exists()
    assert (tmp_path / "order_value_vs_delivery.png").exists()
def test_boxplots(sample_data, tmp_path):
    create_boxplots(sample_data, tmp_path)
    assert (tmp_path / "delivery_time_boxplot.png").exists()
    assert (tmp_path / "order_value_boxplot.png").exists()
def test_skewness(sample_data):
    result = calculate_skewness(sample_data)
    assert "delivery_time" in result
    assert "order_value" in result
    assert "distance_km" in result
def test_anova(sample_data):
    result = run_anova(sample_data)
    assert result["f_statistic"] >= 0
    assert 0 <= result["p_value"] <= 1
    assert "conclusion" in result
def test_anova_insufficient_groups():
    data = pd.DataFrame({
        "delivery_zone": ["North", "North"],
        "delivery_time": [20, 25]
    })
    with pytest.raises(ValueError):
        run_anova(data)
def test_full_analysis(sample_data, test_config, tmp_path, monkeypatch):
    test_config["plots_dir"] = str(tmp_path / "plots")
    test_config["output_dir"] = str(tmp_path / "output")
    monkeypatch.setattr(
        "analysis.BASE_DIR",
        tmp_path
    )
    results = run_analysis(sample_data, test_config)
    assert results["record_count"] == 120
    assert "anova" in results
    assert "skewness" in results
