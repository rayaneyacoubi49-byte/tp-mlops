import mlflow
import mlflow.sklearn
import joblib
import os

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp8-explicabilite")

model = joblib.load("models/model.pkl")

fichiers = [
    "reports/shap_global.png",
    "reports/shap_benali.png",
    "reports/shap_montant.png",
    "reports/pdp_ice.png",
    "reports/monotonie.png",
    "reports/metrics.json",
    "MODEL_CARD.md"
]

with mlflow.start_run(run_name="foret-tp8-explicabilite"):
    mlflow.sklearn.log_model(
        model,
        name="modele",
        skops_trusted_types=["sklearn.tree._tree.Tree"]
    )

    for fichier in fichiers:
        if os.path.exists(fichier):
            mlflow.log_artifact(fichier)
            print("Journalise :", fichier)
        else:
            print("Fichier absent :", fichier)

print("Journalisation MLflow terminee.")
