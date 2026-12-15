from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BASE_DIR = Path(__file__).resolve().parent

COLUMNS = [
    "buying",
    "maint",
    "doors",
    "persons",
    "lug_boot",
    "safety",
    "target",
]


def train():
    df = pd.read_csv(
        BASE_DIR / "data" / "car.csv",
        names=COLUMNS,
        dtype=str,
    )

    print("Dataset shape:", df.shape)
    print("Missing values:", df.isnull().sum().sum())

    X = df.drop(columns=["target"])
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    model = Pipeline([
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ("classifier", RandomForestClassifier(
            n_estimators=200,
            random_state=42,
        )),
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("Accuracy:", accuracy)

    if accuracy < 0.90:
        raise RuntimeError("Model accuracy is below 90%")

    print(classification_report(y_test, predictions))

    model_dir = BASE_DIR / "models"
    model_dir.mkdir(exist_ok=True)

    joblib.dump(model, model_dir / "car_model.joblib")

    print("Model saved successfully!")


if __name__ == "__main__":
    train()