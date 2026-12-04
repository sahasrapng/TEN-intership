
import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency


# Appointment status summary
def appointment_summary(df):
    if df.empty:
        return {
            "total": 0,
            "booked": 0,
            "completed": 0,
            "cancelled": 0,
            "no_show": 0
        }

    return {
        "total": len(df),
        "booked": int((df["status"] == "Booked").sum()),
        "completed": int((df["status"] == "Completed").sum()),
        "cancelled": int((df["status"] == "Cancelled").sum()),
        "no_show": int((df["status"] == "No-show").sum())
    }


# Doctor-wise appointment count
def doctor_analysis(df):
    if df.empty:
        return pd.DataFrame(columns=["doctor_name", "appointments"])

    return (
        df.groupby("doctor_name")
        .size()
        .reset_index(name="appointments")
        .sort_values("appointments", ascending=False)
    )


# Specialization-wise appointment count
def specialization_analysis(df):
    if df.empty:
        return pd.DataFrame(columns=["specialization", "appointments"])

    return (
        df.groupby("specialization")
        .size()
        .reset_index(name="appointments")
        .sort_values("appointments", ascending=False)
    )


# Calculate no-show percentage
def no_show_rate(df):
    if df.empty:
        return 0.0

    return round(
        (df["status"] == "No-show").mean() * 100, 2
    )


# Patient age statistics using NumPy
def age_statistics(df):
    if df.empty:
        return {
            "average_age": 0.0,
            "median_age": 0.0
        }

    ages = df["age"].to_numpy()

    return {
        "average_age": round(float(np.mean(ages)), 2),
        "median_age": float(np.median(ages))
    }
# Explore association between specialization and appointment status
def appointment_status_test(df):
    if df.empty:
        raise ValueError("Dataset cannot be empty!")

    table = pd.crosstab(
        df["specialization"],
        df["status"]
    )

    if table.shape[0] < 2 or table.shape[1] < 2:
        raise ValueError("Not enough categories for statistical testing!")

    chi2, p_value, degrees, expected = chi2_contingency(table)

    return {
        "chi_square": round(float(chi2), 4),
        "p_value": round(float(p_value), 4),
        "degrees_of_freedom": int(degrees)
    }
