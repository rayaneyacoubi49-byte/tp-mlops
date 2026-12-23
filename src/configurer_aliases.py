
import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("http://127.0.0.1:5000")
client = MlflowClient()

client.set_registered_model_alias("fraude", "staging", "2")
client.set_registered_model_alias("fraude", "production", "1")

client.update_model_version(
    name="fraude",
    version="1",
    description="Meilleur modele : F1 = 0.8669",
)

print("staging -> version 2")
print("production -> version 1")
