"""API de la partie B, reservee aux tests locaux."""
import logging
import time
import uuid

import joblib
from fastapi import FastAPI

from api.commun import (
    CHEMIN_MODELE, VERSION_MODELE, Prediction, Transaction, health, informations,
    modele, predire,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
journal = logging.getLogger("fraude-api")


def model_info():
    info = informations()
    # Conserver aussi les deux noms deja utilises dans le projet.
    return {**info, "version": info["version_modele"], "features": info["variables"]}


def creer_api(*, recharger=False):
    app = FastAPI(title="API de detection de fraude", version=VERSION_MODELE)
    app.get("/health")(health)
    app.get("/v1/model-info")(model_info)

    @app.post("/v1/predict", response_model=Prediction)
    def predict(t: Transaction):
        debut = time.perf_counter()
        m = joblib.load(CHEMIN_MODELE) if recharger else modele
        resultat = predire(t, m, uuid.uuid4().hex[:8])
        journal.info(
            "prediction id=%s version=%s proba=%.4f duree_ms=%.1f",
            resultat.id_requete, VERSION_MODELE, resultat.probabilite,
            (time.perf_counter() - debut) * 1000,
        )
        return resultat

    return app


app = creer_api()
