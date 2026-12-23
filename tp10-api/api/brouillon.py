"""Temoin de validation des etapes 12 et 14, monte en memoire dans les tests.

Aucune cle, aucune journalisation des entrees, aucun serveur a lancer.
Le seul ecart etudie est le dictionnaire libre du brouillon, apres debug=False.
"""
import pandas as pd
from fastapi import FastAPI

from api.commun import modele


def creer_temoin():
    temoin = FastAPI(debug=False)

    @temoin.post("/v1/predict")
    def predict(donnees: dict):
        X = pd.DataFrame([donnees])[["montant", "anciennete", "freq_24h", "nuit"]]
        p = float(modele.predict_proba(X)[0, 1])
        return {"fraude": p > 0.5, "probabilite": round(p, 4)}

    return temoin
