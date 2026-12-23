# TP 11 - Bilan

Parcours : React Native (Expo), navigateur Windows. Model 1.0.0, reprise du TP10.

## Contrat (etape 3)
| Champ envoye | Type | Bornes |
|---|---|---|
| montant | float | > 0 et <= 1 000 000 MAD |
| anciennete | int | 0 a 600 mois |
| freq_24h | int | 0 a 500 |
| nuit | int | 0 ou 1 |

Reponse : fraude (bool), probabilite (float), version_modele (str), id_requete (str).
GET /health : 200 ; POST /v1/predict : 200, 401, 422, 429. CORS : 8081 et 8082 autorises (200), 9999 refuse (400).

## Flask et Django (etapes 4 a 9)
| Test | Flask v1 | Flask v2 | Django |
|---|---|---|---|
| Benali | 0.8899 | 0.8899 | 0.8899 |
| montant -5 | 0.0011 (verdict absurde) | Valeur hors bornes | Refuse, aucune ligne historique |
| montant abc | Refuse | Refuse | Formulaire invalide |
| API arretee | Sans objet | Sans objet | Service de prediction indisponible |
| 250, 84, 1, jour | - | - | 0.0 |
| 12000, 2, 15, nuit | - | - | 1.0 |

Les controles ont ete executes sur le modele local; Django a enregistre les trois dossiers avec les references 28c38e54, 2cd3f143, e650fc0f. La consultation admin a aussi ete verifiee par un test Django isole. Quatre tests Django ont reussi.

## Plan de tests
| Test | Obtenu (verification locale du service) |
|---|---|
| Mobile, Benali | 0.8899, fraude, version 1.0.0, ref. 4b67d977 |
| Montant -5 | Donnees saisies invalides. |
| Mauvaise cle | Application non autorisee. |
| API inaccessible | Pas de connexion au service. |
| Serveur muet, delai 8 s | Le service ne repond pas, reessayez. |
| CORS origine inconnue | preflight HTTP 400, en-tete d'autorisation absent |
| Django -5 | refuse ; historique inchange |
| Mode avion | Non effectue (parcours navigateur, telephone facultatif) |

Les tests du service sont reproductibles via verifier_local.py. Les preuves ci-dessus sont tirees des sorties reelles, pas d'une capture d'ecran du navigateur. Les journaux de la campagne locale sont ignores par Git.

## Questions du sujet (reponses concises)
1. Le modele est une fonction mathematique qui ne connait pas les contraintes metier. Les bornes sont verifiees dans la version 2 Flask, le formulaire Django et l'API (Pydantic), avant la prediction.
2. Flask embarque le modele : chaque site doit etre redeploye pour actualiser sa copie. Django appelle un contrat REST stable : seule l'API est mise a jour lorsque le contrat reste compatible.
3. models : schema et historique ; forms : validation ; views : logique HTTP, appel et sauvegarde ; urls : routes ; admin : consultation. La base conserve les champs du dossier pour l'historique; le journal ne conserve que reference, version, probabilite et duree.
4. CORS est une politique imposee par le navigateur. Django appelle de serveur a serveur, et une application native n'est pas une page web. Ajouter explicitement http://localhost:8090 a ORIGINES_WEB puis redemarrer.
5. Dans l'emulateur, localhost designe l'emulateur lui-meme. 10.0.2.2 est un alias du poste dans Android Emulator uniquement; kIsWeb choisit localhost pour le navigateur. Pour un vrai telephone, utiliser l'IP privee du poste, sur un reseau autorise.
6. Tester le service separe les erreurs reseau/HTTP de l'interface. Sans delai, le serveur muet laisserait l'ecran en attente indefiniment.
7. Initial, chargement, resultat, erreur. Desactiver le bouton pendant l'appel evite les doublons et un affichage concurrent incoherent.
8. Les routes, entetes, adresse/port et formats du contrat restent les memes: seul le deploiement change.
9. La cle reste cote serveur Django; une cle dans une application cliente est extractible. En production: HTTPS, authentification utilisateur, jetons courts et limites de debit; pas de secret permanent dans l'application.
10. Publier une API HTTPS avec certificat valide et configurer l'application en HTTPS. Conserver les protections Android, ne pas autoriser globalement HTTP clair.

## Verification finale (23 decembre 2026)
- Expo SDK 58 : export web reussi, bundle produit; interface testee dans le navigateur sur le port 8081. Benali 0.8899 (ref. 0137b062), -5 affiche Donnees saisies invalides.
- Flask v2 : Benali 0.8899 et -5 refuse, dans le navigateur sur le port 5000.
- Django : Benali 0.8899 (ref. 108b6420) affiche dans le navigateur, port 8080; 4 tests Django reussis.
- Image Docker fraude-api:tp11 construite. Mobile Benali 0.8899 ref. d2b64c11 ; Django 1800 ref. 04d3e7cf, 250 ref. 9d6ede1e, 12000 ref. b70cf646. Les references d2b64c11 et b70cf646 sont confirmees dans les logs Docker.
- Conteneur arrete : mobile Pas de connexion au service.; Django Service de prediction indisponible, sans nouvel historique. Sans CORS : preflight HTTP 400 sans Access-Control-Allow-Origin. Les tests Docker ont termine sans erreur; seuls les deux conteneurs de test crees par verifier_conteneur.py ont ete supprimes. Image conservee pour TP12.
- Les cas changement de cle, delai de 8 s et CORS ont ete effectues par la couche service/HTTP, pas tous en interaction visuelle. Les captures d'ecran exhaustives du bareme ne sont pas livrees; aucun PDF supplementaire n'a ete cree. Le compte admin personnel est a creer avec le mot de passe choisi par l'etudiant.
