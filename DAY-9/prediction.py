
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score


# Prepare data for no-show prediction
def prepare_data(df):
    required_columns = [
        "age",
        "previous_visits",
        "status"
    ]

    if not all(column in df.columns for column in required_columns):
        raise ValueError("Required prediction columns are missing!")

    data = df[
        ["age", "previous_visits", "status"]
    ].copy()

    data["no_show"] = (
        data["status"] == "No-show"
    ).astype(int)

    if data[["age", "previous_visits"]].isnull().any().any():
        raise ValueError("Missing prediction values found!")

    if not data["age"].between(0, 120).all():
        raise ValueError("Invalid patient age!")

    if (data["previous_visits"] < 0).any():
        raise ValueError("Previous visits cannot be negative!")

    return data[["age", "previous_visits", "no_show"]]


# Train no-show prediction model
def train_model(df):
    data = prepare_data(df)

    if len(data) < 6:
        raise ValueError("At least 6 records are required!")

    if data["no_show"].nunique() < 2:
        raise ValueError("Both no-show and attended records are required!")

    X = data[["age", "previous_visits"]]
    y = data["no_show"]

    if y.value_counts().min() < 2:
        raise ValueError("At least 2 records per class are required!")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.3,
        random_state=42,
        stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    return model, round(float(accuracy) * 100, 2)
# Predict no-show risk for a new appointment
def predict_no_show(model, age, previous_visits):
    if not 0 <= age <= 120:
        raise ValueError("Invalid patient age!")

    if previous_visits < 0:
        raise ValueError("Previous visits cannot be negative!")

    input_data = pd.DataFrame([{
        "age": age,
        "previous_visits": previous_visits
    }])

    prediction = model.predict(input_data)

    return "Potential No-show" if prediction[0] == 1 else "Likely to Attend"
