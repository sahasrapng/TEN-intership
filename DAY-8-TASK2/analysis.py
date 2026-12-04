
import pandas as pd
from pathlib import Path


# Load library borrowing dataset
def load_data():
    file_path = Path(__file__).parent / "library_data.csv"

    if not file_path.exists():
        raise FileNotFoundError("Library dataset not found!")

    df = pd.read_csv(file_path)

    required_columns = [
        "transaction_id",
        "book_id",
        "book_name",
        "category",
        "member_id",
        "issue_date",
        "due_date",
        "return_date",
        "status"
    ]

    # Check required columns
    if not all(column in df.columns for column in required_columns):
        raise ValueError("Dataset is missing required columns!")

    # Convert date columns
    for column in ["issue_date", "due_date", "return_date"]:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    if df[["issue_date", "due_date"]].isnull().any().any():
        raise ValueError("Invalid issue or due dates found!")

    if df["transaction_id"].duplicated().any():
        raise ValueError("Duplicate transaction IDs found!")

    if not df["status"].isin(["Returned", "Borrowed"]).all():
        raise ValueError("Invalid borrowing status found!")

    return df


# Calculate borrowing statistics
def get_statistics(df):
    total_issued = len(df)

    returned = (df["status"] == "Returned").sum()

    borrowed = (df["status"] == "Borrowed").sum()

    overdue = (
        (df["status"] == "Borrowed") &
        (df["due_date"] < pd.Timestamp.today().normalize())
    ).sum()

    return {
        "total_issued": total_issued,
        "returned": int(returned),
        "borrowed": int(borrowed),
        "overdue": int(overdue)
    }


# Monthly borrowing analysis
def monthly_borrowing(df):
    if df.empty:
        return pd.DataFrame(columns=["month", "borrowings"])

    result = (
        df.groupby(df["issue_date"].dt.to_period("M"))
        .size()
        .reset_index(name="borrowings")
    )

    result["month"] = result["issue_date"].astype(str)

    return result[["month", "borrowings"]]


# Most borrowed books
def popular_books(df):
    return (
        df.groupby("book_name")
        .size()
        .reset_index(name="borrow_count")
        .sort_values("borrow_count", ascending=False)
    )

# Borrowing by category
def category_analysis(df):
    return (
        df.groupby("category")
        .size()
        .reset_index(name="borrow_count")
        .sort_values("borrow_count", ascending=False)
    )
