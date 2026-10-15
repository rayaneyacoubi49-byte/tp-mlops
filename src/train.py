
import sys
import mlflow
import mlflow.sklearn
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from pathlib import Path

n_estimators = int(sys.argv[1]) if len(sys.argv) > 1 else 200
max_depth = int(sys.argv[2]) if len(sys.argv) > 2 else 8

df = pd.read_csv("data/transactions.csv")

X = df[["montant", "anciennete", "freq_24h", "nuit"]]
y = df["fraude"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=7, stratify=y
)

model = RandomForestClassifier(
    n_estimators=n_estimators,
    max_depth=max_depth,
    random_state=7,
    class_weight="balanced"
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)
f1 = f1_score(y_test, predictions)

mlflow.set_experiment("fraude-tp1")

with mlflow.start_run():
    mlflow.log_param("n_estimators", n_estimators)
    mlflow.log_param("max_depth", max_depth)
    mlflow.log_metric("f1_score", f1)
    mlflow.sklearn.log_model(model, "model", skops_trusted_types=["sklearn.tree._tree.Tree"])

    print(f"n_estimators : {n_estimators}")
    print(f"max_depth : {max_depth}")
    print(f"F1-score : {f1:.4f}")
    print("Modèle enregistré dans MLflow.")
