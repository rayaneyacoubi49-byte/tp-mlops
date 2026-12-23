"""Contrat et calcul communs aux trois variantes du service."""
from pathlib import Path

import joblib
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

VERSION_MODELE = "1.0.0"
CHEMIN_MODELE = Path(__file__).resolve().parents[1] / "models" / "model.pkl"
modele = joblib.load(CHEMIN_MODELE)


class Transaction(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    montant: float = Field(gt=0, le=1_000_000, description="Montant en MAD")
    anciennete: int = Field(ge=0, le=600, description="Anciennete du compte en mois")
    freq_24h: int = Field(ge=0, le=500, description="Operations sur les dernieres 24 h")
    nuit: int = Field(ge=0, le=1, description="1 si l'operation a lieu la nuit")


class Prediction(BaseModel):
    fraude: bool
    probabilite: float = Field(ge=0, le=1)
    version_modele: str
    id_requete: str


def health():
    return {"statut": "ok", "modele_charge": modele is not None}


def informations():
    return {"version_modele": VERSION_MODELE, "variables": list(modele.feature_names_in_)}


def predire(t: Transaction, classifieur, rid: str) -> Prediction:
    X = pd.DataFrame([t.model_dump()])
    p = float(classifieur.predict_proba(X)[0, 1])
    return Prediction(
        fraude=p > 0.5,
        probabilite=round(p, 4),
        version_modele=VERSION_MODELE,
        id_requete=rid,
    )
