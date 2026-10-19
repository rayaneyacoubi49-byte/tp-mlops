import yaml
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier

with open("params.yaml", encoding="ascii") as f:
    p = yaml.safe_load(f)["entrainement"]

tr = pd.read_csv("data/prepare/train.csv")
X, y = tr.drop(columns="fraude"), tr["fraude"]

m = RandomForestClassifier(
    n_estimators=p["n_estimators"],
    max_depth=p["max_depth"],
    random_state=42
).fit(X, y)

joblib.dump(m, "models/model.pkl")
print("entrainement : modele ecrit dans models/model.pkl")
