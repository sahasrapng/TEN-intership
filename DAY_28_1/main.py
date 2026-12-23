from src.pipeline import run_pipeline


if __name__ == "__main__":
    data, metrics = run_pipeline()

    print("\nPERSONAL FINANCE TRACKER")
    print("-----------------------")
    print(f"Records processed: {metrics['records_processed']:,}")
    print(f"Total sales: ₹{metrics['total_sales']:,.2f}")
    print(f"Average transaction: ₹{metrics['average_transaction']:,.2f}")
    print(f"Runtime: {metrics['runtime_seconds']:.4f} seconds")
    print("\nDataset generated successfully.")
