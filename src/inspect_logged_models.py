
from mlflow.tracking import MlflowClient

client = MlflowClient(tracking_uri="http://127.0.0.1:5000")
experiment = client.get_experiment_by_name("tp3-registre")

print("Experiment:", experiment.name)

models = client.search_logged_models(
    experiment_ids=[experiment.experiment_id],
    max_results=20,
)

for model in models:
    print("\nModel record:")
    print(model)
