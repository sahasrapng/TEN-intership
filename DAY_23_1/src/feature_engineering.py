
"""Engineer helper variables from historical attendance."""

from pathlib import Path

import numpy as np
import pandas as pd


VALID_STATUSES = {"Present", "Absent", "Late", "Leave"}


def validate_data(dataframe):

    required = {
        "student_id",
        "department",
        "date",
        "status"
    }

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a DataFrame.")

    if dataframe.empty:
        raise ValueError("Attendance dataset cannot be empty.")

    missing = required - set(dataframe.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    dataframe = dataframe[list(required)].copy()

    if dataframe.isnull().any().any():
        raise ValueError("Missing values found.")

    dataframe["student_id"] = pd.to_numeric(
        dataframe["student_id"],
        errors="raise"
    )

    if (
        (dataframe["student_id"] <= 0).any()
        or (dataframe["student_id"] % 1 != 0).any()
    ):
        raise ValueError("Student IDs must be positive integers.")

    dataframe["student_id"] = dataframe["student_id"].astype(int)

    dataframe["date"] = pd.to_datetime(
        dataframe["date"],
        errors="raise"
    )

    if not set(dataframe["status"]).issubset(VALID_STATUSES):
        raise ValueError("Invalid attendance status.")

    if dataframe.duplicated(
        subset=["student_id", "date"]
    ).any():
        raise ValueError("Duplicate student-date entries found.")

    if dataframe.groupby("student_id")["department"].nunique().max() > 1:
        raise ValueError("A student cannot belong to multiple departments.")

    return dataframe.sort_values(
        ["student_id", "date"]
    ).reset_index(drop=True)


def maximum_absence_streak(statuses):

    longest = 0
    current = 0

    for status in statuses:

        if status == "Absent":
            current += 1
            longest = max(longest, current)

        elif status != "Leave":
            current = 0

    return longest


def engineer_features(dataframe, config):

    dataframe = validate_data(dataframe)

    historical_days = int(config["historical_days"])
    prediction_days = int(config["prediction_days"])

    expected_days = historical_days + prediction_days

    if dataframe.groupby("student_id").size().nunique() != 1:
        raise ValueError("Every student must have equal record counts.")

    if dataframe.groupby("student_id").size().iloc[0] != expected_days:
        raise ValueError("Unexpected number of attendance days.")

    features = []

    for student_id, group in dataframe.groupby("student_id"):

        group = group.sort_values("date").reset_index(drop=True)

        history = group.iloc[:historical_days].copy()
        future = group.iloc[historical_days:].copy()

        # Exclude leave from attendance denominator.
        eligible = history[history["status"] != "Leave"]

        total_days = len(eligible)

        if total_days == 0:
            raise ValueError("Student has no eligible attendance days.")

        attended = eligible["status"].isin(
            ["Present", "Late"]
        ).sum()

        present = (eligible["status"] == "Present").sum()
        absent = (eligible["status"] == "Absent").sum()
        late = (eligible["status"] == "Late").sum()

        dates = pd.to_datetime(history["date"])

        # Date-based features.
        history["weekday"] = dates.dt.weekday
        history["month"] = dates.dt.month
        history["is_weekend"] = (dates.dt.weekday >= 5).astype(int)

        weekday_data = history[
            (history["weekday"] < 5)
            & (history["status"] != "Leave")
        ]

        weekend_data = history[
            (history["weekday"] >= 5)
            & (history["status"] != "Leave")
        ]

        weekday_rate = (
            weekday_data["status"].isin(["Present", "Late"]).mean()
            if len(weekday_data) else 0
        )

        weekend_rate = (
            weekend_data["status"].isin(["Present", "Late"]).mean()
            if len(weekend_data) else 0
        )

        # Recent attendance components.
        first_half = history.iloc[:historical_days // 2]
        recent_half = history.iloc[historical_days // 2:]

        def attendance_rate(part):

            eligible_part = part[
                part["status"] != "Leave"
            ]

            if eligible_part.empty:
                return 0.0

            return float(
                eligible_part["status"].isin(
                    ["Present", "Late"]
                ).mean()
            )

        first_rate = attendance_rate(first_half)
        recent_rate = attendance_rate(recent_half)

        # Attendance rates across 10-day blocks.
        block_rates = []

        for start in range(0, historical_days, 10):

            block = history.iloc[start:start + 10]

            block_rates.append(attendance_rate(block))

        # Monthly components.
        monthly_rates = []

        for month, month_group in history.groupby(
            pd.to_datetime(history["date"]).dt.month
        ):
            monthly_rates.append(attendance_rate(month_group))

        # Future target: only used as the prediction label.
        future_target = attendance_rate(future)

        features.append({

            "student_id": int(student_id),

            "department": str(group["department"].iloc[0]),

            "total_eligible_days": int(total_days),

            "present_ratio": present / total_days,

            "absent_ratio": absent / total_days,

            "late_ratio": late / total_days,

            "leave_ratio": (
                history["status"].eq("Leave").mean()
            ),

            "attendance_rate": attended / total_days,

            "weekday_attendance_rate": weekday_rate,

            "weekend_attendance_rate": weekend_rate,

            "first_half_attendance": first_rate,

            "recent_half_attendance": recent_rate,

            "attendance_trend": recent_rate - first_rate,

            "attendance_consistency": (
                float(np.std(block_rates))
            ),

            "attendance_std": (
                float(np.std(block_rates))
            ),

            "best_block_attendance": max(block_rates),

            "worst_block_attendance": min(block_rates),

            "monthly_attendance_mean": float(
                np.mean(monthly_rates)
            ),

            "monthly_attendance_std": float(
                np.std(monthly_rates)
            ),

            "max_absence_streak": maximum_absence_streak(
                history["status"].tolist()
            ),

            "historical_day_count": historical_days,

            "future_attendance_percentage": future_target * 100

        })

    result = pd.DataFrame(features)

    output = Path(config["feature_file"])
    output.parent.mkdir(parents=True, exist_ok=True)

    result.to_csv(output, index=False)

    return result
