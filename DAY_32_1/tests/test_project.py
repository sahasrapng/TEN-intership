
import pandas as pd
import pytest

from src.data_generator import generate_sales
from src.validation import validate_sales
from src.analysis import analyze_sales


def test_generate_100000_records():
    df = generate_sales(100000)
    assert len(df) == 100000


def test_reproducible_generation():
    df1 = generate_sales(100, 42)
    df2 = generate_sales(100, 42)
    pd.testing.assert_frame_equal(df1, df2)


@pytest.mark.parametrize("count", [0, -1, 1.5, True])
def test_invalid_record_count(count):
    with pytest.raises(ValueError):
        generate_sales(count)


def test_validation_success():
    df = generate_sales(100)
    assert validate_sales(df) is True


def test_duplicate_sale_id():
    df = generate_sales(100)
    df.loc[1, "sale_id"] = df.loc[0, "sale_id"]

    with pytest.raises(ValueError):
        validate_sales(df)


def test_negative_revenue():
    df = generate_sales(100)
    df.loc[0, "revenue"] = -100

    with pytest.raises(ValueError):
        validate_sales(df)


def test_hires_cannot_exceed_applications():
    df = generate_sales(100)
    df.loc[0, "successful_hires"] = df.loc[0, "applications"] + 1

    with pytest.raises(ValueError):
        validate_sales(df)


def test_missing_column():
    df = generate_sales(100).drop(columns=["location"])

    with pytest.raises(ValueError):
        validate_sales(df)


def test_empty_dataframe():
    df = generate_sales(100).iloc[0:0]

    with pytest.raises(ValueError):
        validate_sales(df)


def test_analysis_results():
    df = generate_sales(100)
    results = analyze_sales(df)

    assert results["total_revenue"] > 0
    assert results["total_applications"] > 0
    assert results["total_hires"] >= 0


def test_empty_analysis():
    with pytest.raises(ValueError):
        analyze_sales(pd.DataFrame())
