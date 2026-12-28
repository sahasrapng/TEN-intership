
import pandas as pd


def analyze_sales(df):
    if df.empty:
        raise ValueError("Cannot analyse an empty dataset")

    data = df.copy()
    data["month"] = data["sale_date"].dt.to_period("M").astype(str)

    monthly_sales = (
        data.groupby("month", as_index=False)["revenue"]
        .sum()
        .sort_values("month")
    )

    category_sales = (
        data.groupby("job_category", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )

    location_sales = (
        data.groupby("location", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )

    channel_sales = (
        data.groupby("recruitment_channel", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )

    return {
        "total_revenue": float(data["revenue"].sum()),
        "total_applications": int(data["applications"].sum()),
        "total_hires": int(data["successful_hires"].sum()),
        "average_fee": float(data["average_fee"].mean()),
        "monthly_sales": monthly_sales,
        "category_sales": category_sales,
        "location_sales": location_sales,
        "channel_sales": channel_sales
    }
