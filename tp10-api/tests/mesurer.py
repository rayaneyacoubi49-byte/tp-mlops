"""Execute les quatre scenarios du TP sur la boucle locale Windows."""
from contextlib import contextmanager
from datetime import datetime, timezone
from importlib.metadata import version
import hashlib
import json
from pathlib import Path
import platform
import socket
import subprocess
import sys
import tempfile
import time

import requests

from charge import mesurer


@contextmanager
def serveur(module, port, workers):
    with socket.socket() as test:
        test.bind(("127.0.0.1", port))  # Ne jamais utiliser un serveur deja actif.
    base = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory() as tmp:
        journal = Path(tmp) / "serveur.log"
        with journal.open("wb") as sortie:
            proc = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", f"api.{module}:app",
                 "--host", "127.0.0.1", "--port", str(port), "--workers", str(workers)],
                stdout=sortie, stderr=subprocess.STDOUT,
            )
        try:
            fin = time.monotonic() + 120
            while time.monotonic() < fin and proc.poll() is None:
                if journal.read_bytes().count(b"Application startup complete.") >= workers:
                    try:
                        if requests.get(base + "/health", timeout=2).json()["modele_charge"]:
                            break
                    except requests.RequestException:
                        pass
                time.sleep(0.2)
            else:
                raise RuntimeError(journal.read_text(errors="replace")[-1000:])
            yield base + "/v1/predict"
        finally:
            if proc.poll() is None:
                # Uniquement l'arbre du processus que ce script vient de creer.
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                               check=True, stdout=subprocess.DEVNULL)
                proc.wait(timeout=15)


if __name__ == "__main__":
    resultats = {
        "debut_utc": datetime.now(timezone.utc).isoformat(),
        "systeme": platform.platform(), "python": platform.python_version(),
        "versions": {nom: version(nom) for nom in
                     ("fastapi", "uvicorn", "scikit-learn", "joblib", "pandas", "requests")},
        "modele_sha256": hashlib.sha256(Path("models/model.pkl").read_bytes()).hexdigest(),
        "mesures": [],
    }
    for module, port, workers, n, c in [
        ("main", 8000, 1, 200, 1), ("main_lent", 8001, 1, 200, 1),
        ("main", 8000, 1, 400, 20), ("main", 8000, 2, 400, 20),
    ]:
        print(f"api.{module} - {workers} processus", flush=True)
        with serveur(module, port, workers) as url:
            ligne = mesurer(url, n, c)
            resultats["mesures"].append({"module": module, "workers": workers, **ligne})
    print(json.dumps(resultats, indent=2))
    if any(m["succes"] != m["requetes"] for m in resultats["mesures"]):
        sys.exit("Au moins une prediction a echoue, verifier les mesures.")
    Path("mesures-tp10.json").write_text(json.dumps(resultats, indent=2) + "\n", encoding="utf-8")
