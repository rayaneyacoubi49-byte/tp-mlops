
from mlflow.tracking import MlflowClient

client = MlflowClient(tracking_uri="http://127.0.0.1:5000")
run_id = "8b0fdbbaaafc4de58b5274908ede3ec1"

print("Artifacts for rf-500-16:")
for artifact in client.list_artifacts(run_id):
    print("-", artifact.path)
