# TP 10 · Bilan de l’API de détection de fraude

**23 décembre 2026 · Windows 11 · Python 3.13.14 · Docker Desktop, moteur 29.9.3**

La probabilité du dossier de Mme Benali est restée à **0,8899** pendant les 1 200 appels de mesure et lors du contrôle de l’image. Le rechargement du modèle multiplie la médiane par **3,79**. Avec 20 clients, le passage d’un à deux processus multiplie le débit par **1,93**.

## Audit des étapes 1 à 5

- Le client, les deux exemples de la partie A, le modèle, l’API versionnée, le script de charge et les cinq tests existaient. Les cinq tests ont réussi avant modification. Le fichier `models/model.pkl` a la même empreinte SHA-256 que `../models/fraude.pkl`.
- Pour les deux serveurs de l’étape 2, le dossier valide donne 200 et 0,8899. Avec `montant=abc`, Flask renvoie 500 en HTML et FastAPI 422 en JSON avec la position `body.montant`. Vérification en mémoire et par appels HTTP réels.
- La route `/v1/model-info` de la partie B utilisait `version` et `features`. Elle fournit aussi `version_modele` et `variables` comme dans le sujet. La version sécurisée expose seulement les deux noms du sujet. La santé et les métadonnées donnent 200 dans la partie B. Montant négatif et champ inattendu donnent 422, la mauvaise méthode 405, l’ancienne route 404.
- Les cinq tests d’origine sont maintenant exécutés sur les deux variantes. Le modèle et les schémas sont communs. Seul le chargement supplémentaire dans la variante lente distingue les deux chemins de calcul.

## Mesures des étapes 6 et 7

| Configuration | Clients | Succès | Taux | Durée | Débit | Médiane | p95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 · Modèle chargé au démarrage | 1 | 200/200 | 100 % | 29,47 s | 6,79 req/s | 139,4 ms | 243,5 ms |
| 6 · Modèle rechargé à chaque appel | 1 | 200/200 | 100 % | 107,34 s | 1,86 req/s | 528,5 ms | 831,8 ms |
| 7 · Un processus | 20 | 400/400 | 100 % | 49,25 s | 8,12 req/s | 2 371,2 ms | 3 104,0 ms |
| 7 · Deux processus | 20 | 400/400 | 100 % | 25,48 s | 15,70 req/s | 1 233,5 ms | 2 021,6 ms |

Les [mesures non arrondies](mesures-tp10.json) contiennent les versions, l’heure de début en UTC et l’empreinte du modèle. Les rapports sont calculés avant arrondi. Chaque ligne correspond à une série sur `POST /v1/predict`, en HTTP sur `127.0.0.1`, avec Uvicorn sans rechargement automatique. Le serveur lent utilise le port 8001 et les autres séries le port 8000. Le démarrage et la vérification de santé précèdent le chronométrage. Le script attend les deux démarrages pour la dernière série.

Le client mesure chaque aller-retour avec `perf_counter` et ouvre une connexion par requête. Un succès exige HTTP 200 et la probabilité attendue. Le débit est le nombre de requêtes divisé par la durée totale. Pour suivre le sujet, le p95 est la valeur d’indice `int(0.95 * N)` dans la série triée à partir de zéro, soit la 191e ou la 381e valeur. Les résultats dépendent de cette machine et de sa charge.

## Sécurité des étapes 8 à 16

Le témoin local reproduit uniquement la prédiction sans validation du brouillon, en mémoire et avec le débogage désactivé. Les mentions « sujet » indiquent une observation décrite par l’enseignant, sans reproduction locale. Aucune interception, recherche de clé ou image contenant une clé en dur n’a été réalisée.

| Pratique | Contrôle | Brouillon ou témoin | Version sécurisée vérifiée |
|---|---|---|---|
| 1. HTTPS | Vérification du certificat côté client | HTTP en clair dans le sujet. Pas d’interception. | Sans autorité locale, certificat refusé. Avec elle, TLS 1.3 et santé 200 sur les ports 8443 et 8082. |
| 2. Clé d’API | Accès aux routes de prédiction et d’information | Clé faible dans le sujet. Aucun essai par dictionnaire. | 401 sans clé sur les deux routes, 401 avec un secret de test distinct en mémoire, 200 avec la clé valide. Santé publique. |
| 3. Secrets | Historique, environnement et fichiers de l’image | Secret en dur dans le sujet. Image vulnérable non construite. | Aucune mention de `API_KEY` dans l’historique, variable absente avant injection, aucun `.env` ou dossier de certificats dans l’application. Le service refuse un démarrage sans clé. |
| 4. Validation | Six dossiers du sujet dans le même ordre | Le témoin renvoie 200, 200, 500, 200, 500, 500. | Six refus 422 en HTTPS dans Docker. Un test vérifie aussi que le modèle n’est pas appelé. |
| 5. Débit | 100 appels autorisés avec une fenêtre initialement vide | Aucune limite dans le sujet. Série sur le brouillon non exécutée. | Sur un processus local, **60 réponses 200 et 40 réponses 429 en 8,93 s**. Présence de `Retry-After`. Expiration vérifiée avec une horloge contrôlée. |
| 6. Erreurs | Texte à la place du montant et panne simulée | Le témoin corrigé répond 500 et `Internal Server Error` sans trace. | 422 sur le texte, 500 générique sur une panne simulée. La valeur reçue, les chemins et les détails internes restent absents de la réponse. |
| 7. Privilèges | Utilisateur et création d’un fichier témoin | Un conteneur Python éphémère sans réseau ni montage, exécuté en root, a créé le fichier. | `app`, UID et GID 10001. `touch models/temoin` échoue avec `Permission denied`. Le modèle appartient à root en mode 0444 et son empreinte reste identique. |
| 8. Journal | Lecture des événements JSON | Le sujet décrit une clé et un dossier client inscrits en clair. Ce comportement est exclu du témoin. | Journal local de la série de quota avec 61 codes 200, dont la santé, 2 codes 401 et 40 codes 429. Dans Docker, 3 codes 200, 2 codes 401 et 6 codes 422. Aucune clé ni donnée d’entrée relevée. |

Les six entrées sont un montant négatif, `nuit=7`, un montant de `1e300`, un champ supplémentaire, un montant texte et l’absence de `nuit`. Le témoin a notamment produit 0,0011 pour le montant négatif et 0,8899 pour `nuit=7`.

Exemple réel de journal Docker, associé à la réponse par le même identifiant de requête.

```json
{"horodatage":"2026-12-23T19:12:25.781853+00:00","id_requete":"a284b73b85884acdba5413917b5cfd5e","version_modele":"1.0.0","route":"/v1/predict","statut":200,"duree_ms":138.39,"probabilite":0.8899}
```

## Vérification finale et limites

- **40 tests pytest réussis**. Deux avertissements ont été observés avec le chargement automatique des extensions tierces désactivé. Starlette signale l’usage de `httpx` par TestClient et pandas signale le dépassement numérique de `1e300` dans le témoin sans schéma.
- L’image **`fraude-api:securisee`** utilise Python 3.13, FastAPI 0.146.0, pandas 3.0.6 et scikit-learn 1.9.1, en accord avec l’environnement du projet. Les versions de FastAPI et pandas diffèrent des exemples du sujet. `pip check` a réussi dans l’image. Le client de test local utilise `httpx` déjà installé dans le projet.
- Le conteneur sert directement en HTTPS sur le port local 8082. Les certificats de test sont montés en lecture seule et la clé est injectée au démarrage. Les fichiers secrets restent hors du dépôt et de OneDrive. Le quota en mémoire est propre à un processus et ne limite pas les 401.
- L’image est conservée pour la suite. Les serveurs et conteneurs de vérification ont été arrêtés.

## Correspondance avec les livrables de l’étape 17

Le [compte rendu](compte-rendu-tp10.md) répond aux neuf questions. Son [annexe illustrée](output/pdf/compte-rendu-tp10.pdf) présente cinq captures des sorties de la vérification finale. La campagne de mesure initiale et son fichier JSON sont inchangés.

| Étape | Preuve dans l’annexe | Portée du contrôle |
|---|---|---|
| 2 | [A2 · Flask et FastAPI](annexe/02-comparaison.png) | Les réponses à `montant=abc` sont visibles sur les deux serveurs. |
| 4 et 5 | [B1 · Routes](annexe/03-routes.png) et [A1 · pytest](annexe/01-pytest.png) | Sept appels HTTP et 40 tests réussis. |
| 9 | [B2 · Certificat](annexe/04-https.png) | Contrôle direct de confiance TLS. Aucune capture d’interception HTTP ou HTTPS. |
| 10 | [B2 · Accès](annexe/04-https.png) | Réponses 401 et 200 sans puis avec la clé locale. Aucun essai par dictionnaire. |
| 15 | [C · Docker](annexe/05-docker.png) | `whoami` et contrôle de l’écriture sur deux conteneurs. Le témoin root isolé remplace l’image vulnérable. |

Les adaptations des étapes 9, 10 et 15 restent à valider par l’enseignant. Le [guide de reproduction](README.md) précise les commandes utilisées.
