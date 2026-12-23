"""Client TP10. Avec --cle-locale, la cle ne figure pas dans la commande."""
import sys
from urllib.parse import urlsplit

import requests
from dotenv import dotenv_values

from init_local import DOSSIER

methode, url, args = sys.argv[1].upper(), sys.argv[2], sys.argv[3:]
destination = urlsplit(url)
entetes = {}
if "--cle" in args or "--cle-locale" in args:
    if destination.scheme != "https" or destination.hostname not in {"localhost", "127.0.0.1", "::1"}:
        sys.exit("Les cles du TP sont reservees au serveur HTTPS local.")
    if "--cle-locale" in args:
        args.remove("--cle-locale")
        entetes["X-API-Key"] = dotenv_values(DOSSIER / ".env")["API_KEY"]
    else:
        i = args.index("--cle")
        entetes["X-API-Key"] = args[i + 1]
        args = args[:i] + args[i + 2:]


def valeur(texte):
    for conversion in (int, float):
        try:
            return conversion(texte)
        except ValueError:
            pass
    return texte


corps = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}
for a in args:
    champ, texte = a.split("=", 1)
    corps[champ] = valeur(texte)

with requests.Session() as session:
    session.trust_env = False
    r = session.request(
        methode, url, headers=entetes, timeout=10, allow_redirects=False,
        verify=str(DOSSIER / "certs" / "client.pem"),
        json=corps if methode == "POST" else None,
    )

print(r.status_code, r.reason)
print(r.text[:400])
