import re
import pandas as pd


def clean_jobs(records):
    if not records:
        raise ValueError("No job records were scraped.")

    df = pd.DataFrame(records)

    if df.empty:
        raise ValueError("Scraped dataset is empty.")

    # Standardize column names
    df.columns = [
        re.sub(
            r"_+",
            "_",
            re.sub(
                r"[^a-zA-Z0-9]+",
                "_",
                str(column).strip().lower()
            )
        ).strip("_")
        for column in df.columns
    ]

    # Clean text values
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].astype("string").str.strip()

        df[column] = df[column].replace(
            ["", "nan", "None", "N/A", "null"],
            pd.NA
        )

    # Remove completely empty records
    df = df.dropna(how="all")

    # Remove duplicate records
    df = df.drop_duplicates()

    # Add a consistent record identifier
    df.insert(
        0,
        "record_id",
        range(1, len(df) + 1)
    )

    return df.reset_index(drop=True)
