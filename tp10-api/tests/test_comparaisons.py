"""Controles locaux des parties A et B et du temoin sans schema."""
import pytest
from fastapi.testclient import TestClient

import fastapi_app
import flask_app
from api.brouillon import creer_temoin
from api.main import app

BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


def test_flask_et_fastapi():
    flask = flask_app.app.test_client()
    fastapi = TestClient(fastapi_app.app)
    assert flask.post("/predict", json=BENALI).json["probabilite"] == 0.8899
    assert fastapi.post("/predict", json=BENALI).json()["probabilite"] == 0.8899
    invalide = dict(BENALI, montant="abc")
    erreur = flask.post("/predict", json=invalide)
    assert erreur.status_code == 500 and erreur.mimetype == "text/html"
    refus = fastapi.post("/predict", json=invalide)
    assert refus.status_code == 422 and refus.json()["detail"][0]["loc"] == ["body", "montant"]
    print("Flask", erreur.status_code, erreur.mimetype, "| FastAPI", refus.status_code, refus.text)


def test_routes_et_contrat():
    client = TestClient(app)
    assert client.get("/docs").status_code == 200
    assert client.get("/v1/predict").status_code == 405
    assert client.post("/predict", json=BENALI).status_code == 404
    assert client.post("/v1/predict", json=dict(BENALI, montant=0)).status_code == 422
    info = client.get("/v1/model-info").json()
    assert info["version_modele"] == info["version"] == "1.0.0"
    assert info["variables"] == info["features"] == list(BENALI)


@pytest.mark.parametrize("nom,donnees,statut", [
    ("negatif", dict(BENALI, montant=-5000), 200),
    ("nuit", dict(BENALI, nuit=7), 200),
    ("trop grand", dict(BENALI, montant=1e300), 500),
    ("inconnu", dict(BENALI, role="test"), 200),
    ("texte", dict(BENALI, montant="abc"), 500),
    ("manquant", {k: v for k, v in BENALI.items() if k != "nuit"}, 500),
])
def test_temoin_en_memoire(nom, donnees, statut):
    with TestClient(creer_temoin(), raise_server_exceptions=False) as client:
        r = client.post("/v1/predict", json=donnees)
    print(nom, r.status_code, r.text)
    assert r.status_code == statut
    if statut == 500:
        assert r.text == "Internal Server Error"
