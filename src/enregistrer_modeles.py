
import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("http://127.0.0.1:5000")

client = MlflowClient()
experiment = client.get_experiment_by_name("tp3-registre")

runs = client.search_runs(
    experiment_ids=[experiment.experiment_id],
    order_by=["metrics.f1 DESC"],
    max_results=3,
)

for run in runs:
    model_uri = f"runs:/{run.info.run_id}/model"
    result = mlflow.register_model(model_uri, "fraude")
    print(
        f"Version {result.version} | "
        f"F1 = {run.data.metrics['f1']:.4f} | "
        f"Run = {run.info.run_name}"
    )
