import numpy as np
import pandas as pd
from config import N_RECORDS, RANDOM_STATE
def generate_sales_data(n_records=N_RECORDS):
    if not isinstance(n_records, int) or n_records < 1:
        raise ValueError("Record count must be a positive integer.")
    rng = np.random.default_rng(RANDOM_STATE)
    cities = ["Vizag", "Hyderabad", "Bangalore", "Chennai", "Pune"]
    categories = ["Pizza", "Burgers", "Biryani", "Desserts", "Chinese"]
    products = [
        "Margherita Pizza",
        "Cheese Burger",
        "Chicken Biryani",
        "Chocolate Cake",
        "Noodles"
    ]
    start_date = pd.Timestamp("2025-01-01")
    dates = start_date + pd.to_timedelta(
        rng.integers(0, 365, n_records), unit="D"
    )
    city = rng.choice(cities, n_records)
    category = rng.choice(categories, n_records)
    product = rng.choice(products, n_records)
    quantity = rng.integers(1, 6, n_records)
    unit_price = rng.integers(100, 1001, n_records)
    discount = rng.uniform(0, 0.25, n_records)
    total_amount = quantity * unit_price
    final_amount = total_amount * (1 - discount)
    delivery_time = rng.integers(15, 91, n_records)
    status = rng.choice(
        ["Delivered", "Cancelled", "Pending"],
        n_records,
        p=[0.85, 0.10, 0.05]
    )
    payment_method = rng.choice(
        ["UPI", "Card", "Cash", "Wallet"],
        n_records
    )
    data = pd.DataFrame({
        "order_id": np.arange(1, n_records + 1),
        "order_date": dates,
        "city": city,
        "category": category,
        "product": product,
        "quantity": quantity,
        "unit_price": unit_price,
        "discount": discount.round(3),
        "total_amount": total_amount,
        "final_amount": final_amount.round(2),
        "delivery_time": delivery_time,
        "status": status,
        "payment_method": payment_method
    })
    return data
if __name__ == "__main__":
    from config import DATA_DIR, INPUT_FILE
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_sales_data()
    df.to_csv(INPUT_FILE, index=False)

    print(f"Generated {len(df)} records.")
