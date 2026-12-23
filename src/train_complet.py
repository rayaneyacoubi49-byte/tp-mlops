
from mlflow.tracking import MlflowClient

client = MlflowClient(tracking_uri="http://127.0.0.1:5000")

experiment = client.get_experiment_by_name("tp3-registre")
runs = client.search_runs(
    experiment_ids=[experiment.experiment_id],
    filter_string="",
    max_results=10,
    order_by=["metrics.f1 DESC"],
)

for run in runs:
    print("\nRun:", run.data.tags.get("mlflow.runName"))
    print("Run ID:", run.info.run_id)
    models = client.search_logged_models(
        experiment_ids=[experiment.experiment_id],
        filter_string=f"source_run_id = '{run.info.run_id}'",
    )
    print("Logged models:", len(models))
    for model in models:
        print("Model ID:", model.model_id)
        print("Status:", model.status)
        print("Artifact location:", model.artifact_location)
