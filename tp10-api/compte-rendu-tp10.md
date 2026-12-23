# TP 10 · Déployer et sécuriser l’API de détection de fraude

**Rayane Yacoubi** · EMSI Rabat · 5ème année IIR

Déploiement d'applications intelligentes

**Compte rendu · 23 décembre 2026 · Windows 11 et Python 3.13.14**

Les quatre séries ont donné **1 200 prédictions conformes sur 1 200**. Le dossier de Mme Benali produit une probabilité de fraude de **0,8899** avec le modèle 1.0.0. Les [mesures](mesures-tp10.json) et le [bilan](bilan-tp10.md) détaillent le protocole et les contrôles.

## 1. Quelle réponse aide le développeur pour `montant=abc` ?

FastAPI renvoie **422** avec un objet JSON qui désigne `body.montant` et précise qu’un nombre est attendu. L’application cliente peut cibler le champ à corriger. La version Flask du TP laisse parvenir le texte au modèle et renvoie **500** avec une page HTML générique. Le client ne sait pas quelle valeur corriger. Les deux versions renvoient 200 sur le dossier valide.

## 2. Comment distinguer 404, 405 et 422 ?

**404** signifie que la route demandée n’existe pas, comme `POST /predict` dans l’API versionnée. **405** indique qu’une route existe mais refuse la méthode, comme `GET /v1/predict` qui attend un POST. **422** indique que la méthode et la route conviennent mais que le corps est invalide. Un montant négatif et un champ supplémentaire ont chacun produit ce refus.

## 3. Quel est le coût du rechargement du modèle ?

Sur 200 appels par variante avec un client, la médiane passe de **139,4 ms** à **528,5 ms**. Le rechargement multiplie la latence médiane par **3,79**. Chaque appel relit et désérialise le même fichier. Les cinq tests passent sur les deux variantes car ils vérifient les réponses et les refus sans mesurer les délais. Un test de performance avec un seuil sur la médiane et le p95 détecterait la régression. Un test qui compte les appels à `joblib.load` permettrait aussi d’en identifier la cause.

## 4. Que changent deux processus pour le débit et le quota ?

Avec 20 clients et 400 requêtes, le débit passe de **8,12 à 15,70 req/s**, soit un facteur **1,93**. Chaque processus Uvicorn possède sa propre mémoire. Deux processus sécurisés pourraient donc accepter jusqu’à 120 appels par clé en 60 secondes si les requêtes se répartissent entre eux. Le test de quota a utilisé un seul processus. Pour garantir 60 appels au total, il faudrait partager le compteur avec des opérations atomiques, par exemple via Redis ou une passerelle.

## 5. Une clé aléatoire de 43 caractères suffit-elle en HTTP ?

Non. La longueur de la clé rend sa découverte par hasard difficile. En HTTP, l’en-tête qui la transporte reste lisible sur le trajet. Il faut associer **une clé forte et HTTPS avec vérification du certificat**. Le client a refusé le certificat sans l’autorité de test, puis a négocié TLS 1.3 avec cette autorité. Ce contrôle a eu lieu directement entre le client et le serveur.

## 6. Comment limiter les échecs d’authentification ?

Le quota actuel s’applique après authentification. Une clé refusée produit un **401** sans consommer ce quota. Je placerais une seconde limite en amont, à la passerelle, par source et sur l’ensemble du service. Un délai progressif, des réponses 429 et une alerte sur les séries de 401 ralentiraient les essais. La source doit être établie par le serveur ou un proxy de confiance. Cette mesure est une proposition de déploiement.

## 7. Pourquoi deux exclusions pour le secret et où le conserver ?

`.gitignore` écarte le fichier local des nouveaux ajouts ordinaires à Git. `.dockerignore` l’exclut du contexte transmis au constructeur de l’image. Ces deux circuits sont indépendants. Ici, la clé est générée hors du dossier synchronisé et fournie au lancement. En production, un coffre de secrets doit contrôler l’accès du service, tracer les lectures et permettre la rotation de la clé.

## 8. Pourquoi une prédiction pour `nuit=7` est-elle dangereuse ?

Le témoin sans schéma a répondu **200 et 0,8899** pour une valeur qui devrait être binaire. Un système de décision pourrait bloquer une transaction sur la foi de cette réponse apparemment valide. Une erreur 500 signalerait au moins l’échec du calcul. La version sécurisée répond 422 avant l’inférence et permet au client de corriger le dossier.

## 9. Qui assure chacune des huit protections ?

| Pratique | Dans le code de l’API | Au déploiement |
|---|---|---|
| 1. HTTPS | Refus du schéma HTTP | Uvicorn termine TLS avec un certificat monté en lecture seule. |
| 2. Clé d’API | Lecture de l’en-tête et comparaison à temps constant | Génération, distribution et révocation de la clé de service. |
| 3. Secrets | Lecture depuis l’environnement et refus de démarrer sans clé valide | Exclusions Git et Docker, injection au lancement, coffre en production. |
| 4. Validation | Types stricts, bornes et refus des champs inconnus | Le modèle local provient d’une source maîtrisée. |
| 5. Débit | Fenêtre glissante de 60 s et réponse 429 | Compteur partagé nécessaire avec plusieurs processus. |
| 6. Erreurs | Validation sans écho des valeurs et erreur 500 générique | Mode débogage désactivé et journaux internes protégés. |
| 7. Privilèges | Aucun besoin d’écrire le modèle | Utilisateur non privilégié et modèle en lecture seule. |
| 8. Journal | Événements JSON, identifiant et durée sans clé ni corps | Collecte, contrôle des accès, rétention et alertes. |

Le sujet de référence est le TP 10 Windows, pages 7 à 11 et 15 à 20. Les recommandations de production s’appuient sur les fiches OWASP relatives à [HTTPS](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html), à [l’authentification des API](https://api-security.owasp.org/editions/2023/en/0xa2-broken-authentication/) et à [la gestion des secrets](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html).

## Annexe · Captures des contrôles fonctionnels

Les cinq captures proviennent des vérifications locales du 23 décembre 2026. Chrome a capturé les fichiers texte produits par les tests, sans modification des résultats. Les durées et les identifiants des requêtes sont propres à chaque exécution. Les mesures des étapes 6 et 7 restent celles de la campagne initiale.

### A1 · Exécution des tests

Les 40 tests ont réussi en 15,45 s. Les deux avertissements concernent le client de test HTTP et le dépassement numérique provoqué par `1e300` dans le témoin sans schéma.

![Résultat de pytest pour les trois fichiers de tests](annexe/01-pytest.png)

### A2 · Comparaison de Flask et FastAPI

Le même dossier valide produit 0,8899 sur les deux serveurs. Pour `montant=abc`, Flask renvoie une page HTML avec le code 500. FastAPI désigne le champ fautif dans sa réponse JSON 422.

![Comparaison des réponses HTTP de Flask et de FastAPI](annexe/02-comparaison.png)

### B1 · Routes et validation de la partie B

Les requêtes valides renvoient 200. Les deux entrées invalides donnent 422, la méthode incorrecte 405 et l’ancienne route 404.

![Résultats réels de sept appels HTTP à l’API versionnée](annexe/03-routes.png)

### B2 · Certificat et authentification

La validation échoue sans l’autorité locale et réussit en TLS 1.3 avec elle. La prédiction passe de 401 à 200 avec la clé locale, puis `nuit=7` est refusé avec le code 422.

![Contrôle du certificat et réponses HTTPS sans clé et avec la clé locale](annexe/04-https.png)

### C · Permissions et réponses dans Docker

Dans le témoin isolé, root crée un fichier vide. Dans le conteneur sécurisé, `whoami` renvoie `app` et `touch` échoue dans `models/`. Le fichier du modèle appartient à root et reste en lecture seule.

![Permissions Docker, contrôle HTTPS, refus des six entrées et journal JSON](annexe/05-docker.png)

Le journal contient trois réponses 200, deux 401 et six 422. L’identifiant de la prédiction figure aussi dans l’événement JSON. La clé de service et les données du dossier ne figurent pas dans ce journal.

**Périmètre des démonstrations.** Aux étapes 9 et 10, les contrôles directs de TLS et de la clé remplacent l’interception et les essais par dictionnaire. À l’étape 15, un conteneur Python isolé, sans serveur, sans secret et sans réseau, remplace l’image vulnérable. Ces adaptations restent à valider par l’enseignant.
