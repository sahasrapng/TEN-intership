
import pandas as pd
import json
from pathlib import Path


BASE_DIR = Path(__file__).parent

# Load external configuration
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
    print(df.info())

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
    print(
        df[["patients", "waiting_time"]]
        .apply(pd.to_numeric, errors="coerce")
        .std()
    )


def clean_dataset(df, method="ffill"):

    if method not in ["ffill", "bfill"]:
        raise ValueError("Method must be ffill or bfill")

    df = df.copy()

    required_columns = [
        "appointment_id", "doctor", "department",
        "appointment_date", "patients", "waiting_time"
    ]

    if not all(col in df.columns for col in required_columns):
        raise ValueError("Required columns are missing")

    # Remove duplicate appointments
    df = df.drop_duplicates(
        subset=["appointment_id"],
        keep="first"
    )

    # Convert invalid numerical values into missing values
    for column in ["patients", "waiting_time"]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    # Convert dates
    df["appointment_date"] = pd.to_datetime(
        df["appointment_date"], errors="coerce"
    )

    # Sort records before filling
    df = df.sort_values(
        ["doctor", "appointment_date"]
    )

    # Fill missing values within the same doctor
    df[["patients", "waiting_time"]] = (
        df.groupby("doctor")[
            ["patients", "waiting_time"]
        ].transform(lambda group: group.ffill().bfill()
                    if method == "ffill"
                    else group.bfill().ffill())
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


if __name__ == "__main__":

    input_path = BASE_DIR / config["input_file"]
    output_path = BASE_DIR / config["output_file"]

    original = load_dataset(input_path)

    examine_dataset(original)

    cleaned = clean_dataset(
        original,
        config["fill_method"]
    )

    compare_standard_deviation(original, cleaned)

    save_dataset(cleaned, output_path)

    print("\nHospital dataset cleaning completed!")
