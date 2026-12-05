
import json
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / "config.json", "r") as file:
    config = json.load(file)


def load_dataset(file_path):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Dataset not found")

    df = pd.read_csv(path)

    if df.empty:
        raise ValueError("Dataset is empty")

    return df


def examine_dataset(df):
    print("\n--- DATASET EXAMINATION ---")
    print("\nDataset information:")
    df.info()

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate records:")
    print(df.duplicated().sum())

    print("\nInvalid numerical values:")

    for column in ["patients", "waiting_time"]:
        converted = pd.to_numeric(df[column], errors="coerce")
        invalid = df[column].notna() & converted.isna()
        print(f"{column}: {invalid.sum()}")

    print("\nStandard deviation before cleaning:")

    numeric_data = df[["patients", "waiting_time"]].apply(
        pd.to_numeric, errors="coerce"
    )

    print(numeric_data.std())


def clean_dataset(df, method="ffill"):

    if method not in ["ffill", "bfill"]:
        raise ValueError("Method must be ffill or bfill")

    df = df.copy()

    required_columns = [
        "appointment_id",
        "doctor",
        "department",
        "appointment_date",
        "patients",
        "waiting_time"
    ]

    if not all(column in df.columns for column in required_columns):
        raise ValueError("Required columns are missing")

    df = df.drop_duplicates(
        subset=["appointment_id"],
        keep="first"
    )

    for column in ["patients", "waiting_time"]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    df["appointment_date"] = pd.to_datetime(
        df["appointment_date"], errors="coerce"
    )

    df = df.sort_values(
        ["doctor", "appointment_date"]
    )

    columns_to_fill = ["patients", "waiting_time"]

    def fill_group(group):
        if method == "ffill":
            return group.ffill().bfill()
        return group.bfill().ffill()

    df[columns_to_fill] = (
        df.groupby("doctor", dropna=False)[columns_to_fill]
        .transform(fill_group)
    )

    return df.reset_index(drop=True)


def compare_standard_deviation(original, cleaned):

    columns = ["patients", "waiting_time"]

    before = original[columns].apply(
        pd.to_numeric, errors="coerce"
    ).std()

    after = cleaned[columns].std()

    comparison = pd.DataFrame({
        "Before Cleaning": before,
        "After Cleaning": after
    })

    print("\n--- STANDARD DEVIATION COMPARISON ---")
    print(comparison)

    return comparison


def save_dataset(df, output_path):
    df.to_csv(output_path, index=False)
    print(f"\nCleaned dataset saved to: {output_path}")


def main():

    input_path = BASE_DIR / config["input_file"]
    output_path = BASE_DIR / config["output_file"]

    try:
        original = load_dataset(input_path)

        examine_dataset(original)

        cleaned = clean_dataset(
            original,
            config["fill_method"]
        )

        compare_standard_deviation(original, cleaned)

        save_dataset(cleaned, output_path)

        print("\nHospital dataset cleaning completed!")

    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f"\nError: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
