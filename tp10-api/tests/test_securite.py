"""Tests fonctionnels avec secrets ephemeres et horloge controlee."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import secrets
from types import SimpleNamespace

from fastapi.testclient import TestClient
import pytest

from api import main_securisee as api

BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


@pytest.fixture
def service(monkeypatch):
    cle = secrets.token_urlsafe(32)
    monkeypatch.setenv("API_KEY", cle)
    monkeypatch.delenv("LIMITE_PAR_MINUTE", raising=False)
    lignes = []
    monkeypatch.setattr(api.journal, "info", lignes.append)
    with TestClient(api.app, base_url="https://testserver") as client:
        yield client, {"X-API-Key": cle}, lignes


def test_demarrage_sans_cle(monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="API_KEY"), TestClient(api.app):
        pass


def test_demarrage_limite_invalide(monkeypatch):
    monkeypatch.setenv("API_KEY", secrets.token_urlsafe(32))
    monkeypatch.setenv("LIMITE_PAR_MINUTE", "0")
    with pytest.raises(RuntimeError, match="LIMITE_PAR_MINUTE"), TestClient(api.app):
        pass


def test_transport_et_acces(service):
    client, h, lignes = service
    assert client.get("http://testserver/health").status_code == 400
    assert client.get("/health").json() == {"statut": "ok", "modele_charge": True}
    assert client.get("/docs").status_code == 404
    assert client.get("/v1/model-info").status_code == 401
    sans = client.post("/v1/predict", json=BENALI)
    autre = client.post("/v1/predict", json=BENALI, headers={"X-API-Key": secrets.token_urlsafe(32)})
    assert sans.status_code == autre.status_code == 401
    assert sans.json() == autre.json()
    assert not api.app.state.appels
    assert client.get("/v1/model-info", headers=h).json() == {
        "version_modele": "1.0.0", "variables": list(BENALI),
    }
    assert [json.loads(l)["statut"] for l in lignes] == [400, 200, 404, 401, 401, 401, 200]


def test_prediction_et_journal(service):
    client, h, lignes = service
    r = client.post("/v1/predict?note=valeur-privee", json=BENALI, headers=h)
    assert r.status_code == 200
    resultat = r.json()
    assert resultat["fraude"] is True and resultat["probabilite"] == 0.8899
    assert resultat["version_modele"] == "1.0.0"
    event = json.loads(lignes[0])
    assert event["id_requete"] == r.headers["X-Request-ID"] == resultat["id_requete"]
    assert event["version_modele"] == "1.0.0" and event["probabilite"] == 0.8899
    assert event["duree_ms"] >= 0 and event["statut"] == 200
    assert event["route"] == "/v1/predict" and event["horodatage"]
    assert all(s not in lignes[0] for s in [h["X-API-Key"], "montant", "valeur-privee"])


@pytest.mark.parametrize("corps", [
    dict(BENALI, montant=-5000), dict(BENALI, nuit=7), dict(BENALI, montant=1e300),
    dict(BENALI, role="prive"), dict(BENALI, montant="abc"),
    {k: v for k, v in BENALI.items() if k != "nuit"},
    dict(BENALI, montant=0), dict(BENALI, montant=1_000_001),
    dict(BENALI, anciennete=601), dict(BENALI, anciennete=-1),
    dict(BENALI, freq_24h=501), dict(BENALI, freq_24h=-1),
    dict(BENALI, nuit=-1), dict(BENALI, nuit=True), dict(BENALI, montant="1800"),
])
def test_refus_avant_modele(service, corps, monkeypatch):
    client, h, lignes = service
    monkeypatch.setattr(api, "predire", lambda *args: pytest.fail("Modele appele"))
    r = client.post("/v1/predict", json=corps, headers=h)
    assert r.status_code == 422
    assert "input" not in r.text and "Traceback" not in r.text and "prive" not in r.text
    assert json.loads(lignes[0])["statut"] == 422


def test_json_invalide(service):
    client, h, _ = service
    r = client.post("/v1/predict", content=b'{"montant":', headers={**h, "Content-Type": "application/json"})
    assert r.status_code == 422 and "montant" not in r.text


def test_erreur_interne_discrete(service, monkeypatch):
    client, h, lignes = service

    def panne(*args):
        raise ValueError("detail-interne-sensible")

    monkeypatch.setattr(api, "predire", panne)
    r = client.post("/v1/predict", json=BENALI, headers=h)
    assert r.status_code == 500 and r.json() == {"detail": "Erreur interne"}
    assert json.loads(lignes[0])["statut"] == 500
    assert "detail-interne" not in lignes[0] and h["X-API-Key"] not in lignes[0]


def test_quota_partage_et_expiration(service, monkeypatch):
    client, h, lignes = service
    maintenant = 100.0
    monkeypatch.setattr(api, "time", SimpleNamespace(monotonic=lambda: maintenant,
                                                    perf_counter=api.time.perf_counter))

    def appel(_):
        return client.get("/v1/model-info", headers=h).status_code

    with ThreadPoolExecutor(8) as pool:
        codes = Counter(pool.map(appel, range(100)))
    assert codes == {200: 60, 429: 40}
    assert Counter(json.loads(l)["statut"] for l in lignes) == codes
    maintenant += 59.5
    r = client.post("/v1/predict", json=BENALI, headers=h)
    assert r.status_code == 429 and r.headers["Retry-After"] == "1"
    assert client.get("/health").status_code == 200
    maintenant += 0.5
    assert client.post("/v1/predict", json=BENALI, headers=h).status_code == 200
