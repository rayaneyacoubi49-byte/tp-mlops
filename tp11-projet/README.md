# TP 11 - Projet fraude (Windows)
Toutes les demonstrations sont locales. Parcours choisi : React Native (Expo web).
Depuis tp-mlops, activer .venv puis : pip install -r tp11-projet/requirements-web.txt.
## API
Dans tp11-projet/api, copier .env.example vers .env si necessaire. Ne jamais versionner .env.
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --env-file .env
python verifier_cors.py
Pour un telephone uniquement sur un reseau prive autorise, utiliser l'IP du poste et --host 0.0.0.0.
## Flask
Depuis tp11-projet : python -m flask --app web_flask/app run --port 5000
Variante de demonstration sans bornes : python -m flask --app web_flask/app_v1 run --port 5000
## Django
cd web_django; python manage.py migrate; python manage.py createsuperuser
python manage.py runserver 8080
Historique : http://localhost:8080/admin/
## Mobile
cd app_mobile; npm ci; npm run web
Configuration locale : src/config.js ; test service : node essai.mjs (API active et muet.py sur 8998).
## Docker
Depuis tp11-projet : docker build -t fraude-api:tp11 api
docker run -d --name fraude-tp11 -p 127.0.0.1:8000:8000 --env-file api/.env fraude-api:tp11
docker logs fraude-tp11
Arreter uniquement ce conteneur : docker stop fraude-tp11.
## Contrat
POST /v1/predict, X-API-Key : montant, anciennete, freq_24h, nuit; reponse : fraude, probabilite, version_modele, id_requete.
Benali (1800, 30, 4, 1) -> 0.8899.
Ports : 8000 API, 5000 Flask, 8080 Django, 8081 Expo, 8998 serveur muet.

## Verifications reproductibles (depuis tp11-projet, ports libres)
python verifier_api_flask.py
python verifier_local.py
python verifier_conteneur.py
Dans web_django : python manage.py test fraude
Dans app_mobile : npx expo export --platform web
Le script conteneur utilise exclusivement les noms fraude-tp11 et fraude-tp11-sans-cors s'ils sont libres, puis supprime uniquement les conteneurs qu'il a crees. L'image locale est conservee. Le test mobile en navigateur ne requiert pas d'APK.
