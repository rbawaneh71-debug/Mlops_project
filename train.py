import json
from pathlib import Path

import joblib
import mlflow
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, f1_score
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

# MLflow tracking database
TRACKING_URI = f"sqlite:///{(BASE_DIR / 'mlflow.db').as_posix()}"

EXPERIMENT_NAME = "car-evaluation-experiment"
ACCURACY_THRESHOLD = 0.90


def train():
    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment(EXPERIMENT_NAME)

    with mlflow.start_run():

        # Load dataset
        df = pd.read_csv(
            BASE_DIR / "data" / "car.csv",
            names=COLUMNS,
            dtype=str,
        )

        print("Dataset shape:", df.shape)
        print("Missing values:", df.isnull().sum().sum())

        X = df.drop(columns=["target"])
        y = df["target"]

        # Split dataset
        test_size = 0.2
        random_state = 42

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=test_size,
            random_state=random_state,
            stratify=y,
        )

        # Model parameters
        n_estimators = 200

        model = Pipeline([
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
            ("classifier", RandomForestClassifier(
                n_estimators=n_estimators,
                random_state=random_state,
            )),
        ])

        # Log parameters
        mlflow.log_params({
            "model_type": "RandomForestClassifier",
            "n_estimators": n_estimators,
            "random_state": random_state,
            "test_size": test_size,
            "stratify": True,
            "accuracy_threshold": ACCURACY_THRESHOLD,
        })

        # Log dataset information
        mlflow.log_metrics({
            "dataset_rows": len(df),
            "dataset_columns": len(COLUMNS) - 1,
            "missing_values": int(df.isnull().sum().sum()),
        })

        # Train model
        model.fit(X_train, y_train)

        # Predictions
        predictions = model.predict(X_test)

        # Evaluation metrics
        accuracy = accuracy_score(y_test, predictions)
        macro_f1 = f1_score(y_test, predictions, average="macro")
        weighted_f1 = f1_score(
            y_test,
            predictions,
            average="weighted"
        )

        print("Accuracy:", accuracy)
        print("Macro F1:", macro_f1)
        print("Weighted F1:", weighted_f1)

        print(classification_report(y_test, predictions))

        # Log evaluation metrics
        mlflow.log_metrics({
            "accuracy": accuracy,
            "macro_f1": macro_f1,
            "weighted_f1": weighted_f1,
        })

        # Accuracy validation
        if accuracy < ACCURACY_THRESHOLD:
            raise RuntimeError("Model accuracy is below 90%")

        # Save trained model
        model_dir = BASE_DIR / "models"
        model_dir.mkdir(exist_ok=True)

        model_path = model_dir / "car_model.joblib"
        joblib.dump(model, model_path)

        # Create Data Drift Baseline
        baseline = {
            feature: X_train[feature].value_counts(
                normalize=True
            ).to_dict()
            for feature in X_train.columns
        }

        baseline_path = model_dir / "drift_baseline.json"

        baseline_path.write_text(
            json.dumps(baseline, indent=2),
            encoding="utf-8"
        )

        # Log drift baseline to MLflow
        mlflow.log_artifact(
            str(baseline_path),
            artifact_path="model_files"
        )

        # Log model file as MLflow artifact
        mlflow.log_artifact(
            str(model_path),
            artifact_path="model_files",
        )

        print("Model saved successfully!")
        print("Drift baseline saved successfully!")
        print("MLflow run logged successfully!")


if __name__ == "__main__":
    train()