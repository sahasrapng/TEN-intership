
import pandas as pd


def clean_data(data, fill_method="mean"):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame")

    if data.empty:
        raise ValueError("Input dataset cannot be empty")

    if fill_method not in ["mean", "median", "mode", "zero"]:
        raise ValueError(
            "fill_method must be mean, median, mode, or zero"
        )

    cleaned = data.copy()

    # Remove duplicate records.
    cleaned = cleaned.drop_duplicates()

    numeric_columns = cleaned.select_dtypes(
        include="number"
    ).columns

    categorical_columns = cleaned.select_dtypes(
        exclude="number"
    ).columns

    for column in numeric_columns:
        if cleaned[column].isnull().any():
            if fill_method == "mean":
                value = cleaned[column].mean()
            elif fill_method == "median":
                value = cleaned[column].median()
            elif fill_method == "mode":
                modes = cleaned[column].mode()
                value = modes.iloc[0] if not modes.empty else 0
            else:
                value = 0

            cleaned[column] = cleaned[column].fillna(value)

    for column in categorical_columns:
        if cleaned[column].isnull().any():
            modes = cleaned[column].mode()

            if not modes.empty:
                value = modes.iloc[0]
            else:
                value = "Unknown"

            cleaned[column] = cleaned[column].fillna(value)

    return cleaned.reset_index(drop=True)
