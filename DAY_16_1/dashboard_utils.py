
def monthly_sales(df):
    result = validate_sales_data(df)

    summary = (
        result.set_index("transaction_date")
        .resample("MS")
        .agg(
            revenue=("revenue", "sum"),
            transactions=("transaction_id", "count")
        )
        .reset_index()
    )

    summary.columns = ["month", "revenue", "transactions"]
    return summary
