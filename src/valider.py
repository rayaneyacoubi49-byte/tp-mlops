import yaml
import pandas as pd
import joblib
from sklearn.metrics import f1_score

with open("params.yaml", encoding="ascii") as f:
    params = yaml.safe_load(f)

seuil = params["validation"]["seuil_f1"]

test = pd.read_csv("data/prepare/test.csv")

X_test = test.drop(columns=["fraude"])
y_test = test["fraude"]

model = joblib.load("models/fraude.pkl")
predictions = model.predict(X_test)

f1 = f1_score(y_test, predictions)

print("F1-score :", round(f1, 4))
print("Seuil minimum :", seuil)

if f1 >= seuil:
    print("VALIDATION ACCEPTEE")
else:
    print("VALIDATION REFUSEE")
