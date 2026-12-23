"""Service HTTPS du TP10. Une cle de service et une fenetre par processus."""
from collections import deque
from contextlib import asynccontextmanager
from datetime import datetime, timezone
import json
import logging
import math
import os
import secrets
import time
import uuid

from fastapi import Depends, FastAPI, HTTPException, Request, Security
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from pydantic import ConfigDict

from api.commun import (
    VERSION_MODELE, Prediction, Transaction, health, informations, modele, predire,
)

journal = logging.getLogger("fraude-api.securisee")
journal.setLevel(logging.INFO)
journal.propagate = False
if not journal.handlers:
    journal.addHandler(logging.StreamHandler())

schema_cle = APIKeyHeader(name="X-API-Key", auto_error=False)


class TransactionStricte(Transaction):
    model_config = ConfigDict(strict=True)


@asynccontextmanager
async def demarrage(app: FastAPI):
    cle = os.environ.get("API_KEY", "")
    if len(cle) < 43 or not cle.isascii() or not cle.isprintable() or " " in cle:
        raise RuntimeError("API_KEY absente ou invalide")
    limite = int(os.getenv("LIMITE_PAR_MINUTE", "60"))
    if limite < 1:
        raise RuntimeError("LIMITE_PAR_MINUTE doit etre positive")
    app.state.cle = cle
    app.state.limite = limite
    app.state.appels = deque()
    yield


app = FastAPI(
    title="API de detection de fraude", version=VERSION_MODELE, debug=False,
    lifespan=demarrage, docs_url=None, redoc_url=None, openapi_url=None,
)


async def verifier_cle(request: Request, cle: str | None = Security(schema_cle)):
    if (not cle or not cle.isascii() or len(request.headers.getlist("X-API-Key")) != 1
            or not secrets.compare_digest(cle, request.app.state.cle)):
        raise HTTPException(status_code=401, detail="cle d'API absente ou invalide")


async def limiter_debit(request: Request, _=Depends(verifier_cle)):
    # Une seule cle valide. Pas d'await entre le controle et l'ajout sur la boucle ASGI.
    maintenant = time.monotonic()
    fenetre = request.app.state.appels
    while fenetre and maintenant - fenetre[0] >= 60:
        fenetre.popleft()
    if len(fenetre) >= request.app.state.limite:
        attente = math.ceil(60 - (maintenant - fenetre[0]))
        raise HTTPException(status_code=429, detail="trop de requetes",
                            headers={"Retry-After": str(attente)})
    fenetre.append(maintenant)


@app.exception_handler(RequestValidationError)
async def refus_validation(request: Request, exc: RequestValidationError):
    # Ni la valeur recue, ni un nom de champ fourni librement par le client.
    erreurs = []
    for erreur in exc.errors()[:5]:
        champ = erreur["loc"][-1] if erreur["loc"] else None
        loc = ["body"]
        if champ in Transaction.model_fields:
            loc.append(champ)
        erreurs.append({"loc": loc, "type": erreur["type"]})
    return JSONResponse(status_code=422, content={"detail": erreurs})


@app.middleware("http")
async def tracer(request: Request, call_next):
    debut = time.perf_counter()
    rid = uuid.uuid4().hex
    request.state.id_requete = rid
    try:
        if request.url.scheme != "https":
            reponse = JSONResponse({"detail": "HTTPS requis"}, status_code=400)
        else:
            reponse = await call_next(request)
    except Exception:
        reponse = JSONResponse({"detail": "Erreur interne"}, status_code=500)
    reponse.headers["X-Request-ID"] = rid
    reponse.headers["Cache-Control"] = "no-store"
    evenement = {
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "id_requete": rid, "version_modele": VERSION_MODELE,
        "route": getattr(request.scope.get("route"), "path", "inconnue"),
        "statut": reponse.status_code,
        "duree_ms": round((time.perf_counter() - debut) * 1000, 2),
    }
    if reponse.status_code == 200 and hasattr(request.state, "probabilite"):
        evenement["probabilite"] = request.state.probabilite
    journal.info(json.dumps(evenement))
    return reponse


app.get("/health")(health)
app.get("/v1/model-info", dependencies=[Depends(limiter_debit)])(informations)


@app.post("/v1/predict", response_model=Prediction, dependencies=[Depends(limiter_debit)])
def predict(t: TransactionStricte, request: Request):
    resultat = predire(t, modele, request.state.id_requete)
    request.state.probabilite = resultat.probabilite
    return resultat
