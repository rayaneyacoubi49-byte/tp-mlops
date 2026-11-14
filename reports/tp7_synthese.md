\# TP7 — Automatisation des workflows MLOps



\## 1. Objectif



L'objectif de ce TP est d'automatiser le pipeline MLOps de détection de fraude avec Prefect et Node-RED.



Le travail réalisé permet de déclencher le réentraînement, de contrôler les performances du modèle, de surveiller le service de prédiction et de détecter les incidents.



\## 2. Architecture mise en place



\### Prefect

\- Création d'un workflow Python avec plusieurs tâches.

\- Exécution du pipeline DVC avec `python -m dvc repro`.

\- Lecture des métriques du modèle.

\- Validation automatique avec un seuil F1 de 0.82.

\- Notification du résultat.

\- Création d'un déploiement hebdomadaire : chaque lundi à 06:00.

\- Exécution du déploiement avec un worker Prefect.



\### Node-RED — Déclenchement du réentraînement

\- Création d'un bouton pour lancer le workflow Prefect.

\- Envoi d'une requête HTTP POST à l'API Prefect.

\- Affichage de l'identifiant et de l'état de l'exécution.



\### Node-RED — Surveillance du modèle

\- Envoi automatique d'une transaction de test au service MLflow.

\- Analyse de la prédiction retournée.

\- Détection d'une transaction suspecte.

\- Gestion des erreurs HTTP avec un nœud Catch.

\- Enregistrement des incidents dans `reports/alertes.log`.



\## 3. Résultats des tests



| Test | Résultat | Observation |

|---|---|---|

| Exécution normale Prefect | Réussi | F1 = 0.8636 |

| Contrôle qualité | Réussi | Modèle accepté car F1 ≥ 0.82 |

| Modèle dégradé | Réussi | F1 = 0.2013, modèle rejeté |

| Déploiement hebdomadaire | Réussi | Exécution par le worker |

| Déclenchement Node-RED | Réussi | Exécution Prefect créée |

| Surveillance du modèle | Réussi | Transaction suspecte détectée |

| Arrêt du service | Réussi | Erreur détectée et journalisée |

| Redémarrage du service | Réussi | Prédictions de nouveau disponibles |



Transaction de test : 8500 MAD, effectuée la nuit.



\## 4. Comparaison des outils



| Critère | Prefect | Node-RED | CI (GitHub Actions / GitLab CI) |

|---|---|---|---|

| Déclenchement | Horaire, manuel, événement | Bouton, événement, timer | Push, pull request, événements Git |

| Qui peut modifier ? | Développeurs Python | Utilisateurs autorisés à modifier le flow | Membres autorisés du dépôt |

| Gestion des erreurs | Logs, états, retries | Catch, branches d'erreur, alertes | Logs, statuts, notifications |

| Versionnement | Code Python et déploiements | Export JSON dans Git | Fichiers YAML et code dans Git |

| Usage principal | Orchestration des pipelines | Automatisation low-code et intégration | Tests et validation du code |



\## 5. Réponses aux questions



\### Question 1 — Différence entre orchestrateur, automatisation low-code et CI



Prefect est un orchestrateur. Il organise les tâches Python, gère leur ordre d'exécution, leurs dépendances, leurs états et leurs erreurs.



Node-RED est un outil d'automatisation low-code. Il permet de connecter des événements, des API et des services avec une interface graphique.



La CI (Continuous Integration) automatise les vérifications du code à chaque modification, par exemple les tests unitaires, les tests d'intégration et les contrôles de qualité.



Ces outils sont complémentaires et ne remplacent pas les uns les autres.



\### Question 2 — Que faire si le workflow échoue lundi à 06:00 ?



L'équipe doit consulter le tableau de bord Prefect pour identifier l'exécution en échec, examiner les logs et trouver la tâche responsable.



Node-RED peut compléter cette surveillance en envoyant une alerte lorsqu'un workflow échoue, par exemple par email ou via une API de notification.



Il faut ensuite corriger la cause de l'erreur et relancer le workflow.



\### Question 3 — Pourquoi deux retries sur le pipeline mais aucun sur la validation ?



Le pipeline peut échouer temporairement à cause d'un problème réseau, d'un service indisponible ou d'une erreur temporaire d'exécution. Deux tentatives supplémentaires peuvent permettre de réussir sans intervention humaine.



La validation qualité ne doit pas être répétée automatiquement si le modèle n'atteint pas le seuil F1 requis. Une nouvelle tentative avec les mêmes métriques donnerait normalement le même résultat.



Il faut corriger le modèle avant de relancer la validation.



\### Question 4 — Quels sont les risques d'un bouton accessible à tout le monde ?



Un bouton accessible sans contrôle peut permettre à n'importe qui de déclencher inutilement le réentraînement, de consommer des ressources ou de provoquer plusieurs exécutions simultanées.



Les protections possibles sont :

\- Authentification des utilisateurs.

\- Contrôle des autorisations.

\- Protection de l'API avec un token.

\- Limitation du nombre d'exécutions.

\- Journalisation des actions.

\- Validation des données reçues.



\### Question 5 — Que montre le test de panne et de récupération ?



Lorsque le service MLflow était arrêté, Node-RED a détecté l'erreur de connexion `ECONNREFUSED`.



Le nœud Catch a capturé l'erreur et le message d'incident a été enregistré dans `reports/alertes.log`.



Après le redémarrage du service sur le port 8101, les requêtes HTTP ont de nouveau retourné le code 200 et Node-RED a détecté la transaction suspecte.



Ce test montre l'importance de la surveillance, de la journalisation et de la gestion des erreurs dans un système MLOps.



\### Question 6 — Quels sont les avantages et les risques d'un flow graphique ?



Les avantages :

\- Interface visuelle facile à comprendre.

\- Création rapide d'automatisations.

\- Connexion simple entre plusieurs services.

\- Débogage visuel des flux.



Les risques :

\- Modifications difficiles à suivre sans versionnement.

\- Configuration parfois difficile à reproduire.

\- Dépendance à l'interface graphique.

\- Risque d'erreur lors de modifications manuelles.



L'export JSON permet de versionner le flow dans Git et de suivre ses modifications. Cependant, il ne sauvegarde pas automatiquement tous les éléments externes, comme les identifiants, les paramètres de connexion, les variables d'environnement et les configurations des serveurs.



\### Question 7 — Quel autre événement peut déclencher un workflow ?



Un workflow peut être déclenché lorsqu'une dérive des données est détectée.



Par exemple, un système de surveillance peut comparer la distribution des nouvelles transactions avec celle des données d'entraînement. Si la dérive dépasse un seuil défini, il peut envoyer un événement à Prefect pour déclencher une analyse ou un réentraînement.



D'autres événements possibles sont :

\- L'arrivée d'un nouveau fichier de données.

\- La réception d'une requête API.

\- Une alerte de performance.

\- L'échec d'un service externe.



\## 6. Conclusion



Ce TP a permis de mettre en place une automatisation complète d'un workflow MLOps.



Prefect assure l'orchestration et l'exécution planifiée du pipeline. Node-RED permet de déclencher les traitements et de surveiller le service de prédiction. La gestion des erreurs permet de détecter les interruptions et de conserver une trace des incidents.



La combinaison de ces outils améliore la fiabilité, la traçabilité et la maintenance d'un système de machine learning en production.

