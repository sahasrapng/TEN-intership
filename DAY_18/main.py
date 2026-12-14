import time
from data_cleaner import (
    load_data,
    examine_data,
    calculate_statistics,
    detect_outliers,
    clean_data,
    save_report
)
from config import CLEANED_FILE, RECORD_COUNT
def main():
    start_time = time.perf_counter()

   try:
        print("\nFOOD DELIVERY TRACKER")
        print("=" * 40)

        df = load_data()

        if len(df) != RECORD_COUNT:
            raise ValueError(
                f"Expected {RECORD_COUNT} records, "
                f"but received {len(df)}."
            )

        print(f"\nLoaded records: {len(df)}")

        # Examine original dataset
        examination = examine_data(df)

        print("\nOriginal dataset examination:")
        print("Missing values:", examination["missing_values"])

        # Standard deviation
        statistics = calculate_statistics(df)

        print("\nStandard deviation:")
        for column, values in statistics.items():
            print(
                f"{column}: {values['standard_deviation']:.2f}"
            )

        # Outlier detection
        outliers = detect_outliers(df)

        print("\nOutlier counts:")
        for column, count in outliers.items():
            print(f"{column}: {count}")

        # Clean dataset
        cleaned_df, cleaning_info = clean_data(df)

        # Save cleaned dataset
        CLEANED_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        cleaned_df.to_csv(CLEANED_FILE, index=False)

        # Save quality report
        save_report(
            df,
            cleaned_df,
            statistics,
            outliers,
            cleaning_info
        )

        elapsed = time.perf_counter() - start_time

        print("\nPROCESS COMPLETED")
        print("=" * 40)
        print(f"Records processed: {len(cleaned_df)}")
        print(
            "Remaining missing values:",
            cleaned_df.isna().sum().sum()
        )
        print(f"Execution time: {elapsed:.4f} seconds")
        print(f"Records per second: {len(df) / elapsed:.2f}")

    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"Processing error: {error}")
        raise


if __name__ == "__main__":
    main()
if not INPUT_FILE.exists():
    print("Dataset not found. Generating dataset...")
    generate_dataset()
