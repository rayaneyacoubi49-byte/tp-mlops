"""Controles HTTPS du TP10 sur une instance locale dediee et fraiche."""
import argparse
from collections import Counter
import socket
import ssl
import time

from dotenv import dotenv_values
import requests

from init_local import DOSSIER

BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


def verifier_tls(port):
    for fichier in (None, DOSSIER / "certs" / "client.pem"):
        contexte = ssl.create_default_context(cafile=fichier)
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=5) as TCP:
                with contexte.wrap_socket(TCP, server_hostname="localhost") as tls:
                    if fichier is None:
                        raise RuntimeError("Certificat accepte sans l'autorite locale")
                    print(tls.version(), "- certificat valide pour localhost")
        except ssl.SSLCertVerificationError:
            if fichier is not None:
                raise
            print("Certificat refuse sans l'autorite locale")


def verifier(port, quota):
    url = f"https://127.0.0.1:{port}"
    with requests.Session() as client:
        client.trust_env = False
        client.verify = str(DOSSIER / "certs" / "client.pem")

        def appel(route, statut, corps=None):
            r = client.request("GET" if corps is None else "POST", url + route,
                               json=corps, allow_redirects=False, timeout=15)
            if r.status_code not in statut or not r.headers.get("X-Request-ID"):
                raise RuntimeError(f"Reponse inattendue sur {route} (HTTP {r.status_code})")
            if r.status_code == 200 and route == "/v1/predict":
                data = r.json()
                if (data["probabilite"] != 0.8899 or data["fraude"] is not True
                        or data["version_modele"] != "1.0.0"
                        or data["id_requete"] != r.headers["X-Request-ID"]):
                    raise RuntimeError("Prediction ou identifiant inattendu")
            return r

        fin = time.monotonic() + 120
        while True:
            try:
                health = appel("/health", [200])
                break
            except requests.ConnectionError:
                if time.monotonic() >= fin:
                    raise
                time.sleep(0.5)
        if health.json() != {"statut": "ok", "modele_charge": True}:
            raise RuntimeError("Modele indisponible")
        verifier_tls(port)
        print(url, "/health 200")
        appel("/v1/predict", [401], BENALI)
        appel("/v1/model-info", [401])
        print("Sans cle : prediction 401, informations 401")
        client.headers["X-API-Key"] = dotenv_values(DOSSIER / ".env")["API_KEY"]
        if quota:
            debut = time.monotonic()
            codes = Counter()
            for _ in range(100):
                r = appel("/v1/predict", [200, 429], BENALI)
                codes[r.status_code] += 1
                if r.status_code == 429 and not 1 <= int(r.headers["Retry-After"]) <= 60:
                    raise RuntimeError("Retry-After incorrect")
            print(f"100 predictions en {time.monotonic() - debut:.2f} s", dict(codes))
            if codes != {200: 60, 429: 40}:
                raise RuntimeError("Verifier le quota initial et la duree de la serie")
        else:
            info = appel("/v1/model-info", [200]).json()
            if info != {"version_modele": "1.0.0", "variables": list(BENALI)}:
                raise RuntimeError("Metadonnees incorrectes")
            print("Avec cle : informations 200", info)
            print("Prediction 200", appel("/v1/predict", [200], BENALI).json())
            for corps in [
                dict(BENALI, montant=-5000), dict(BENALI, nuit=7),
                dict(BENALI, montant=1e300), dict(BENALI, role="test"),
                dict(BENALI, montant="abc"), {k: v for k, v in BENALI.items() if k != "nuit"},
            ]:
                r = appel("/v1/predict", [422], corps)
                if "input" in r.text or "Traceback" in r.text:
                    raise RuntimeError("Erreur trop detaillee")
                print("Validation 422", r.json()["detail"][0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, choices=[8443, 8082], default=8443)
    parser.add_argument("--quota", action="store_true", help="100 appels sur une fenetre vide")
    args = parser.parse_args()
    verifier(args.port, args.quota)
