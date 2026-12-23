"""Tests locaux du contrat API (en memoire) et de Flask v1/v2."""
import os, sys
from pathlib import Path
from dotenv import load_dotenv
from fastapi.testclient import TestClient
load_dotenv(Path(__file__).parent / "api" / ".env")
sys.path.insert(0, str(Path(__file__).parent / "api"))
from api.main import app
from web_flask.app import app as flask2
from web_flask.app_v1 import app as flask1
base = dict(montant=1800, anciennete=30, freq_24h=4, nuit=1)
headers = {"X-API-Key": os.environ["API_KEY"]}
with TestClient(app) as cli:
    assert cli.get("/health").status_code == 200
    result = cli.post("/v1/predict", json=base, headers=headers)
    assert result.status_code == 200 and result.json()["probabilite"] == 0.8899
    print("API Benali:", result.json())
    assert cli.post("/v1/predict", json=dict(base,montant=-5), headers=headers).status_code == 422
    assert cli.post("/v1/predict", json=base, headers={"X-API-Key":"cle-perdue"}).status_code == 401
    print("API negative=422, token invalide=401")
    for port,status in [(8081,200),(8082,200),(9999,400)]:
        origin=f"http://localhost:{port}"
        r=cli.options("/v1/predict",headers={"Origin":origin,"Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type,x-api-key"})
        assert r.status_code == status
        assert (r.headers.get("access-control-allow-origin")==origin)==(status==200)
        print("CORS",origin,r.status_code)
for label,web in [("v1",flask1),("v2",flask2)]:
    with web.test_client() as cli:
        r=cli.post("/",data=base); assert "0.8899" in r.get_data(as_text=True)
        r=cli.post("/",data=dict(base,montant=-5)); expected="0.0011" if label=="v1" else "Valeur hors bornes"
        assert expected in r.get_data(as_text=True)
        r=cli.post("/",data=dict(base,montant="abc")); assert "Tous les champs" in r.get_data(as_text=True)
        print("Flask",label,"Benali=0.8899; -5:",expected,"; abc=refuse")
