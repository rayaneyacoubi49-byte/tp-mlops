
from mlflow.tracking import MlflowClient

client = MlflowClient(tracking_uri="http://127.0.0.1:5000")

for alias in ["production", "staging"]:
    model = client.get_model_version_by_alias("fraude", alias)
    print(f"{alias} -> version {model.version}")
