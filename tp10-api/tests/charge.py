"""Mesure locale TP10, sans reutilisation des connexions entre requetes."""
from concurrent.futures import ThreadPoolExecutor
import statistics
import sys
import time

import requests

BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


def mesurer(url, n, clients):
    if n < 1 or clients < 1:
        raise ValueError("N et C doivent etre positifs")

    def envoyer(_):
        debut = time.perf_counter()
        try:
            r = requests.post(url, json=BENALI, timeout=30, allow_redirects=False)
            duree = (time.perf_counter() - debut) * 1000
            ok = r.status_code == 200 and r.json().get("probabilite") == 0.8899
            return duree, ok
        except (requests.RequestException, ValueError, AttributeError):
            return (time.perf_counter() - debut) * 1000, False

    debut_total = time.perf_counter()
    with ThreadPoolExecutor(max_workers=clients) as pool:
        resultats = list(pool.map(envoyer, range(n)))

    duree = time.perf_counter() - debut_total
    latences = sorted(r[0] for r in resultats)
    succes = sum(r[1] for r in resultats)
    mesures = {
        "url": url, "requetes": n, "clients": clients, "succes": succes,
        "taux_pct": 100 * succes / n, "duree_s": duree, "debit_req_s": n / duree,
        "mediane_ms": statistics.median(latences),
        "p95_ms": latences[int(0.95 * n)],  # indice du polycopie, base 0
    }
    print(f"URL              : {url}")
    print(f"Requetes         : {n}")
    print(f"Concurrence      : {clients}")
    print(f"Succes           : {succes}/{n} ({100 * succes / n:.2f} %)")
    print(f"Debit            : {n/duree:.1f} req/s")
    print(f"Latence mediane  : {mesures['mediane_ms']:.1f} ms")
    print(f"Latence p95      : {mesures['p95_ms']:.1f} ms", flush=True)
    return mesures


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/v1/predict"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    clients = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    if mesurer(url, n, clients)["succes"] != n:
        sys.exit(1)
