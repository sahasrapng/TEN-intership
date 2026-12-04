
import pandas as pd
import pytest

from prediction import (
    prepare_data,
    train_model,
    predict_no_show
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "age": [25, 30, 45, 50, 35, 60, 28, 42, 55, 32],
        "previous_visits": [2, 3, 1, 0, 4, 1, 2, 0, 3, 5],
        "status": [
            "Completed", "No-show",
            "Completed", "No-show",
            "Completed", "No-show",
            "Completed", "No-show",
            "Completed", "No-show"
        ]
    })


def test_prepare_data(sample_data):
    result = prepare_data(sample_data)

    assert len(result) == 10
    assert "no_show" in result.columns


def test_no_show_labels(sample_data):
    result = prepare_data(sample_data)

    assert set(result["no_show"].unique()) == {0, 1}


def test_train_model(sample_data):
    model, accuracy = train_model(sample_data)

    assert model is not None
    assert 0 <= accuracy <= 100


def test_predict_no_show(sample_data):
    model, accuracy = train_model(sample_data)

    result = predict_no_show(model, 35, 2)

    assert result in ["Potential No-show", "Likely to Attend"]


def test_invalid_age(sample_data):
    model, accuracy = train_model(sample_data)

    with pytest.raises(ValueError):
        predict_no_show(model, 150, 2)


def test_negative_previous_visits(sample_data):
    model, accuracy = train_model(sample_data)

    with pytest.raises(ValueError):
        predict_no_show(model, 35, -1)


def test_insufficient_data():
    df = pd.DataFrame({
        "age": [25, 30, 40],
        "previous_visits": [1, 2, 3],
        "status": ["Completed", "No-show", "Completed"]
    })

    with pytest.raises(ValueError):
        train_model(df)
