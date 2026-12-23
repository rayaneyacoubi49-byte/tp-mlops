import pytest
from fastapi.testclient import TestClient
from api.main import app
from api.main_lent import app as app_lente

@pytest.fixture(params=[app, app_lente], ids=["main", "main_lent"])
def client(request):
    with TestClient(request.param) as application:
        yield application


BENALI = {
    "montant": 1800,
    "anciennete": 30,
    "freq_24h": 4,
    "nuit": 1
}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["modele_charge"] is True


def test_prediction_benali(client):
    r = client.post("/v1/predict", json=BENALI)
    assert r.status_code == 200
    assert r.json()["probabilite"] == 0.8899
    assert r.json()["version_modele"] == "1.0.0"


def test_montant_negatif(client):
    data = {**BENALI, "montant": -5}
    assert client.post("/v1/predict", json=data).status_code == 422


def test_champ_manquant(client):
    data = {k: v for k, v in BENALI.items() if k != "nuit"}
    assert client.post("/v1/predict", json=data).status_code == 422


def test_champ_supplementaire(client):
    data = {**BENALI, "pays": "MA"}
    assert client.post("/v1/predict", json=data).status_code == 422
