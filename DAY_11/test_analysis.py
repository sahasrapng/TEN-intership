
import pandas as pd
import pytest

from generate_data import generate_dataset, load_config
from scatter_analysis import create_scatter_plot
from boxplot_analysis import create_boxplots
from anova_analysis import perform_anova
from security_audit import audit_security


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "department": [
            "Cardiology", "Cardiology", "Cardiology",
            "Neurology", "Neurology", "Neurology",
            "Dermatology", "Dermatology", "Dermatology"
        ],
        "wait_time_minutes": [
            10, 15, 20,
            25, 30, 35,
            40, 45, 50
        ],
        "satisfaction_score": [
            9, 8, 8,
            7, 7, 6,
            6, 5, 5
        ]
    })


def test_dataset_generation():
    data = generate_dataset()

    assert len(data) == load_config()["dataset_size"]
    assert data["appointment_id"].is_unique
    assert data["wait_time_minutes"].ge(0).all()


def test_scatter_plot(sample_data):
    create_scatter_plot(sample_data)


def test_boxplot(sample_data):
    create_boxplots(sample_data)


def test_anova(sample_data):
    f_statistic, p_value = perform_anova(sample_data)

    assert f_statistic >= 0
    assert 0 <= p_value <= 1


def test_anova_rejects_invalid_significance(sample_data):
    with pytest.raises(ValueError):
        perform_anova(sample_data, 2)


def test_anova_requires_multiple_groups():
    data = pd.DataFrame({
        "department": ["Cardiology", "Cardiology"],
        "wait_time_minutes": [10, 20]
    })

    with pytest.raises(ValueError):
        perform_anova(data)


def test_scatter_rejects_empty_data():
    with pytest.raises(ValueError):
        create_scatter_plot(pd.DataFrame())


def test_boxplot_rejects_missing_columns():
    data = pd.DataFrame({
        "department": ["Cardiology"]
    })

    with pytest.raises(ValueError):
        create_boxplots(data)


def test_security_audit():
    assert audit_security() is True
