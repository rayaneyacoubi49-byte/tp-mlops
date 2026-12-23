"""Prepare une fois les secrets du TP, hors du depot et de OneDrive."""
import os
from pathlib import Path
import secrets
import subprocess
import sys

DOSSIER = Path(os.environ["LOCALAPPDATA"]) / "tp-mlops" / "tp10-api"


if __name__ == "__main__":
    DOSSIER.mkdir(parents=True, exist_ok=True)
    env = DOSSIER / ".env"
    if not env.exists():
        with env.open("x", encoding="ascii") as f:
            f.write("API_KEY=" + secrets.token_urlsafe(32) + "\n")
    certs = DOSSIER / "certs"
    if not certs.exists():
        certs.mkdir()
        subprocess.run([sys.executable, "-m", "trustme", "-d", str(certs)], check=True)
    if not all((certs / nom).is_file() for nom in ("client.pem", "server.key", "server.pem")):
        sys.exit("Certificats incomplets. Aucun fichier existant n'a ete ecrase.")
    print("Secrets locaux prets dans", DOSSIER.resolve())
