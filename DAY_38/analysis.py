from data_cleaning import inspect_dirty_data


def compare_datasets(dirty_df, cleaned_df):
    dirty_report = inspect_dirty_data(dirty_df)
    cleaned_report = inspect_dirty_data(cleaned_df)

    return {
        "dirty_dataset": dirty_report,
        "cleaned_dataset": cleaned_report,
        "records_removed": int(
            len(dirty_df) - len(cleaned_df)
        ),
        "missing_values_before": int(
            dirty_df.isna().sum().sum()
        ),
        "missing_values_after": int(
            cleaned_df.isna().sum().sum()
        )
    }
