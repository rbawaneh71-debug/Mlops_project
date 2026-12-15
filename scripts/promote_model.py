
from pathlib import Path

import mlflow
from mlflow.tracking import MlflowClient

BASE_DIR = Path(__file__).resolve().parent.parent

TRACKING_URI = f"sqlite:///{(BASE_DIR / 'mlflow.db').as_posix()}"
EXPERIMENT_NAME = "car-evaluation-experiment"
ACCURACY_THRESHOLD = 0.90


def promote_model():
    mlflow.set_tracking_uri(TRACKING_URI)

    client = MlflowClient()
    experiment = client.get_experiment_by_name(EXPERIMENT_NAME)

    if experiment is None:
        raise RuntimeError("MLflow experiment not found.")

    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        order_by=["start_time DESC"],
        max_results=1,
    )

    if not runs:
        raise RuntimeError("No training runs found.")

    latest_run = runs[0]
    accuracy = latest_run.data.metrics.get("accuracy")

    if accuracy is None:
        raise RuntimeError("Accuracy metric not found in latest run.")

    print("Latest run ID:", latest_run.info.run_id)
    print("Model accuracy:", accuracy)
    print("Required accuracy:", ACCURACY_THRESHOLD)

    if accuracy >= ACCURACY_THRESHOLD:
        print("PROMOTION APPROVED")
        print("The model passed the accuracy gate.")
        return True

    print("PROMOTION REJECTED")
    print("The model did not meet the accuracy threshold.")
    return False


if __name__ == "__main__":
    promote_model()
