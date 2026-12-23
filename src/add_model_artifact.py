
from pathlib import Path
from mlflow.tracking import MlflowClient

client = MlflowClient(tracking_uri="http://127.0.0.1:5000")

run_id = "8b0fdbbaaafc4de58b5274908ede3ec1"
model_dir = Path(
    "mlartifacts/3/models/"
    "m-9aa022e539ec467fb93d353342e7a6ba/artifacts"
)

if not (model_dir / "MLmodel").exists():
    raise FileNotFoundError(f"Saved model not found: {model_dir}")

client.log_artifacts(
    run_id,
    str(model_dir),
    artifact_path="model",
)

print("Existing model added to the run's artifacts.")
print("Model files:", len(list(model_dir.iterdir())))
