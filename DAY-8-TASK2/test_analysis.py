import pandas as pd
import pytest
from analysis import (
    get_statistics,
    monthly_borrowing,
    popular_books,
    category_analysis
)
@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "transaction_id": [1, 2, 3, 4],
        "book_id": ["B101", "B102", "B101", "B103"],
        "book_name": [
            "Python Basics",
            "The Alchemist",
            "Python Basics",
            "Atomic Habits"
        ],
        "category": [
            "Technology",
            "Fiction",
            "Technology",
            "Self Help"
        ],
        "member_id": ["M01", "M02", "M03", "M04"],
        "issue_date": pd.to_datetime([
            "2026-01-05",
            "2026-01-10",
            "2026-02-05",
            "2026-02-12"
        ]),
        "due_date": pd.to_datetime([
            "2026-01-19",
            "2026-01-24",
            "2026-02-19",
            "2026-02-26"
        ]),
        "return_date": pd.to_datetime([
            "2026-01-17",
            None,
            "2026-02-18",
            None
        ]),
        "status": ["Returned", "Borrowed", "Returned", "Borrowed"]
    })
def test_total_issued(sample_data):
    stats = get_statistics(sample_data)
    assert stats["total_issued"] == 4
def test_returned_books(sample_data):
    stats = get_statistics(sample_data)
    assert stats["returned"] == 2
def test_borrowed_books(sample_data):
    stats = get_statistics(sample_data)
    assert stats["borrowed"] == 2
def test_monthly_borrowing(sample_data):
    result = monthly_borrowing(sample_data)
    assert len(result) == 2
    assert result["borrowings"].sum() == 4
def test_popular_books(sample_data):
    result = popular_books(sample_data)
    assert result.iloc[0]["book_name"] == "Python Basics"
    assert result.iloc[0]["borrow_count"] == 2
def test_category_analysis(sample_data):
    result = category_analysis(sample_data)
    assert result["borrow_count"].sum() == 4
    assert "Technology" in result["category"].values
def test_empty_dataset():
    empty_df = pd.DataFrame(columns=[
        "book_name", "category", "issue_date",
        "due_date", "status"
    ])
    assert len(popular_books(empty_df)) == 0
    assert len(category_analysis(empty_df)) == 0
    assert len(monthly_borrowing(empty_df)) == 0
