# TP 10 · API de détection de fraude

[Mesures et sécurité](bilan-tp10.md) · [Compte rendu](compte-rendu-tp10.md) · [Version PDF](output/pdf/compte-rendu-tp10.pdf)

Les commandes s’exécutent sous PowerShell depuis `tp10-api`. Elles utilisent le Python 3.13 du projet parent. Le modèle est la copie locale vérifiée du fichier de fraude. Ne charger aucun pickle fourni par un client.

## Tests et mesures

```powershell
$py = "..\.venv\Scripts\python.exe"
& $py -m pytest tests -q -p no:cacheprovider
& $py tests\mesurer.py
```

Les bibliothèques sont déjà installées dans cet environnement. Pour un environnement neuf, `requirements-dev.txt` reprend les versions de travail et inclut les dépendances de l’image. Le script de mesure relance Uvicorn sur la boucle locale, attend la disponibilité des processus, exécute les quatre séries et arrête ses propres serveurs. Libérer les ports 8000 et 8001 avant de le lancer. Une exécution réussie **remplace** `mesures-tp10.json`. Le bilan et le compte rendu décrivent la campagne du 23 décembre.

Pour répéter une seule série, démarrer par exemple `& $py -m uvicorn api.main:app --port 8000 --workers 2`, puis lancer dans un autre terminal `& ..\.venv\Scripts\python.exe tests\charge.py http://127.0.0.1:8000/v1/predict 400 20`. Garder les API de démonstration sur la boucle locale.

## HTTPS local

Le script d’initialisation conserve les fichiers existants. Il crée la clé et les certificats de test sous le profil local Windows, hors de OneDrive. Avec Python du Microsoft Store, Windows peut rediriger ce dossier vers le cache privé de Python. La commande ci-dessous résout le chemin physique pour Docker et Uvicorn. L’autorité de test n’est pas ajoutée au magasin de confiance du système.

```powershell
$py = "..\.venv\Scripts\python.exe"
& $py init_local.py
$local = & $py -c "from init_local import DOSSIER; print(DOSSIER.resolve(strict=True))"
& $py -m uvicorn api.main_securisee:app --host 127.0.0.1 --port 8443 `
  --env-file "$local\.env" --ssl-certfile "$local\certs\server.pem" `
  --ssl-keyfile "$local\certs\server.key" --no-access-log --no-proxy-headers --no-server-header
```

Dans un autre terminal, les appels suivants vérifient TLS, les deux routes protégées et les six entrées du sujet. Le client lit la clé localement avec `--cle-locale`. Ne jamais la coller dans une commande ou une capture.

```powershell
$py = "..\.venv\Scripts\python.exe"
& $py verifier_https.py
& $py appel.py POST https://127.0.0.1:8443/v1/predict --cle-locale
```

Pour mesurer le quota, redémarrer le serveur ou laisser expirer la fenêtre de 60 secondes. Exécuter ensuite `& $py verifier_https.py --quota` avant tout autre appel protégé. Cette vérification utilise 100 prédictions locales séquentielles. Le quota par défaut est de 60 appels par minute, partagé par les deux routes pour l’unique clé de service. Arrêter Uvicorn avec Ctrl+C.

## Image sécurisée

```powershell
& ..\.venv\Scripts\python.exe init_local.py
docker build -t fraude-api:securisee .
.\verifier_docker.ps1
```

Le script contrôle l’image puis compare un témoin isolé à un conteneur TP10 temporaire sur `https://127.0.0.1:8082`. Il vérifie l’empreinte du modèle, les droits d’écriture, les réponses et les journaux. Le certificat est monté en lecture seule. Le script arrête son conteneur et conserve l’image pour les TP suivants.

## Captures et démonstrations

Le [compte rendu en PDF](output/pdf/compte-rendu-tp10.pdf) inclut les cinq captures en pages 4 à 6. Les images sont des captures de fichiers texte issus des exécutions locales, ouverts directement dans Chrome. Les commandes de test peuvent être répétées sans afficher la clé.

| Étape | Preuve et périmètre |
|---|---|
| 2 | [Comparaison Flask et FastAPI](annexe/02-comparaison.png) avec dossier valide et `montant=abc`. |
| 4 et 5 | [Routes de la partie B](annexe/03-routes.png) et [40 tests](annexe/01-pytest.png). Pour la démonstration interactive, ouvrir `http://127.0.0.1:8000/docs` sur `api.main:app` et envoyer un montant nul sur `POST /v1/predict`. |
| 9 et 10 | [Certificat, refus et succès d’accès](annexe/04-https.png). Ces contrôles remplacent l’interception et les essais par dictionnaire. |
| 15 | [Utilisateurs et droits d’écriture](annexe/05-docker.png). Le témoin root isolé remplace l’image volontairement vulnérable. |

Les adaptations des étapes 9, 10 et 15 nécessitent l’accord de l’enseignant pour tenir lieu des démonstrations demandées.

Pour l’étape 2, exécuter chaque serveur dans un terminal distinct, puis les deux appels dans un troisième. Fermer les serveurs avec Ctrl+C avant les mesures.

```powershell
# Terminal 1
& ..\.venv\Scripts\python.exe -m flask --app flask_app run --port 5000 --no-reload
# Terminal 2
& ..\.venv\Scripts\python.exe -m uvicorn fastapi_app:app --port 8000
# Terminal 3
& ..\.venv\Scripts\python.exe appel.py POST http://127.0.0.1:5000/predict montant=abc
& ..\.venv\Scripts\python.exe appel.py POST http://127.0.0.1:8000/predict montant=abc
```
