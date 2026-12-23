# TPMLOps — Détection de fraude bancaire

Compte rendu consolidé des TP01 à TP11, incluant le TP04 bis.

Ce document rassemble les réponses aux questions et les informations techniques des douze README fournis. Les résultats de référence de l’énoncé ne constituent pas des mesures locales. Les résultats rapportés dans les README n’ont pas été réexécutés pour cette consolidation. Le TP10 est harmonisé avec le compte rendu PDF disponible du 23 décembre 2026 ; les divergences avec les anciens relevés sont signalées. Le dépôt Git, les artefacts et le PDF final de six pages restent à contrôler.

## Sommaire

- [TP01 — Découvrir la boîte à outils MLOps](#tp01--découvrir-la-boîte-à-outils-mlops)
- [TP02 — Construire un pipeline MLOps simple](#tp02--construire-un-pipeline-mlops-simple)
- [TP03 — Enregistrer modèles et artefacts dans MLflow](#tp03--enregistrer-modèles-et-artefacts-dans-mlflow)
- [TP04 — Versionnement des données avec DVC](#tp04--versionnement-des-données-avec-dvc)
- [TP04 bis — Prendre en main Git et ses équivalents DVC](#tp04-bis--prendre-en-main-git-et-ses-équivalents-dvc)
- [TP05 — Explorer les plateformes AutoML et Low-code](#tp05--explorer-les-plateformes-automl-et-low-code)
- [TP06 — Créer et déployer un modèle via une plateforme AutoML](#tp06--créer-et-déployer-un-modèle-via-une-plateforme-automl)
- [TP07 — Automatiser les workflows MLOps](#tp07--automatiser-les-workflows-mlops)
- [TP08 — Appliquer des techniques XAI](#tp08--appliquer-des-techniques-xai)
- [TP 9 - Conteneurisation Docker et deploiement Kubernetes](#tp-9---conteneurisation-docker-et-deploiement-kubernetes)
- [TP 10 - Bilan des tests de performance et de securite](#tp-10---bilan-des-tests-de-performance-et-de-securite)
- [TP 11 - Projet fraude : modele + API REST + applications web et mobile](#tp-11---projet-fraude--modele--api-rest--applications-web-et-mobile)

---

## TP01 — Découvrir la boîte à outils MLOps

### Questions du compte rendu

#### Question 1

**Quelle différence faites-vous entre un paramètre et une métrique dans MLflow ? Donnez un exemple de chaque.**

Un paramètre est une valeur de configuration définie avant l'entraînement du modèle. Il influence le fonctionnement de l'algorithme.

Par exemple, pour notre modèle Random Forest, `n_estimators=300` représente le nombre d'arbres et `max_depth=12` représente leur profondeur maximale.

Une métrique est une valeur numérique calculée pendant ou après l'entraînement afin d'évaluer les performances du modèle.

Par exemple, `f1_test=0.8636` représente le F1-score obtenu avec une configuration de 300 arbres et une profondeur maximale de 12.

MLflow permet de journaliser ces informations et de comparer les différentes expérimentations.

#### Question 2

**Deux exécutions ont un F1 très proche mais des durées très différentes. Laquelle promouvez-vous, et pourquoi ?**

Je privilégie l'exécution la plus rapide lorsque la différence de F1-score est négligeable et que les deux modèles respectent les exigences de performance.

Dans ce TP, les configurations de 300 et 500 arbres présentent des scores de référence très proches, respectivement 0.8636 et 0.8669.

Si la configuration de 300 arbres nécessite significativement moins de temps et de ressources, elle constitue un meilleur compromis.

La décision de promotion doit également tenir compte de la latence de prédiction, de la consommation de mémoire et de la stabilité du modèle.

#### Question 3

**À quoi sert l'alias production plutôt que le numéro de version dans le code du service d'inférence ?**

L'alias `production` permet de désigner la version du modèle actuellement sélectionnée pour la production sans inscrire son numéro de version directement dans le code.

Le service d'inférence utilise par exemple :

`models:/fraude-tp1@production`

Lorsqu'une nouvelle version est validée, il suffit de réaffecter l'alias à cette version dans le Model Registry de MLflow.

Le code de chargement reste inchangé. Le service doit cependant recharger le modèle pour utiliser la nouvelle version.

Cette approche facilite les mises à jour, la maintenance et le retour à une version précédente en cas de problème.

#### Question 4

**Que contient exactement le fichier .dvc, et pourquoi Git ne doit-il pas suivre le CSV lui-même ?**

Le fichier `data/transactions.csv.dvc` est un fichier de métadonnées qui contient notamment :

- L'empreinte du fichier de données, calculée avec MD5.
- La taille du fichier en octets.
- Le type d'empreinte utilisé.
- Le chemin du fichier suivi.

Le fichier `.dvc` ne contient pas les transactions elles-mêmes. Les données sont conservées dans le stockage géré par DVC, notamment son cache local et éventuellement un stockage distant.

Git suit uniquement ce petit fichier de métadonnées.

Suivre directement de gros fichiers CSV avec Git augmenterait la taille du dépôt à chaque nouvelle version et compliquerait son clonage.

DVC permet ainsi de gérer efficacement les différentes versions des données tout en conservant la traçabilité avec Git.

#### Question 5

**Citez deux informations qu'il faudrait journaliser en plus pour qu'une exécution soit vraiment reproductible.**

Deux informations essentielles sont :

1. La version exacte du code source, identifiée par le hash du commit Git.
2. La version exacte du jeu de données, identifiée par son empreinte DVC.

Ces informations permettent de retrouver le code et les données utilisés lors d'une expérimentation.

Il est également recommandé de conserver les versions de Python et des bibliothèques, la graine aléatoire, les paramètres de découpage des données et la configuration de l'environnement d'exécution.

### Conclusion

Ce TP permet de découvrir les trois fonctions fondamentales du MLOps : le suivi des expérimentations avec MLflow, le versionnement des données et des modèles, ainsi que l'automatisation des entraînements.

Ces pratiques améliorent la traçabilité, la reproductibilité et la maintenance des modèles de Machine Learning.

---

## TP02 — Construire un pipeline MLOps simple

### Questions du compte rendu

#### Question 1

**Pourquoi l'étape d'entraînement ne doit-elle jamais refaire elle-même le découpage train / test ?**

Le découpage des données doit être réalisé dans une étape de préparation indépendante afin de garantir que toutes les expérimentations utilisent les mêmes données d'entraînement et de test.

Si chaque entraînement effectue un nouveau découpage, les modèles risquent d'être évalués sur des observations différentes. Leurs performances ne seraient alors plus directement comparables.

La séparation des étapes permet également de limiter les risques de fuite de données, de faciliter la reproductibilité et d'éviter de répéter inutilement la préparation.

Dans notre pipeline, les données préparées sont utilisées par l'étape d'entraînement sans effectuer un nouveau découpage.

#### Question 2

**Quel intérêt y a-t-il à structurer les exécutions en parent et enfants plutôt qu'en une seule ?**

Les exécutions imbriquées permettent d'organiser le suivi du pipeline dans MLflow.

L'exécution parent représente l'exécution globale du pipeline, tandis que les exécutions enfants représentent ses différentes étapes, comme la préparation, l'entraînement et l'évaluation.

Cette organisation permet :

- De visualiser les différentes étapes du pipeline.
- De retrouver les paramètres et les métriques propres à chaque étape.
- D'identifier plus rapidement l'origine d'une erreur.
- De comparer plusieurs exécutions complètes du pipeline.
- D'améliorer la traçabilité des expérimentations.

Une exécution unique mélangerait toutes ces informations et rendrait leur analyse moins claire.

#### Question 3

**Le seuil de validation est fixé à 0,82. Comment le choisiriez-vous dans un vrai projet ?**

Dans un projet réel, le seuil de validation doit être défini en fonction des besoins métier, des performances d'un modèle de référence et des conséquences des erreurs de prédiction.

Dans le contexte de la détection de fraude, il faut prendre en compte :

- Le coût des transactions frauduleuses non détectées.
- Le coût des fausses alertes.
- La précision et le rappel du modèle.
- Le F1-score obtenu par un modèle de référence.
- Les exigences opérationnelles de l'entreprise.

Le seuil doit être déterminé à partir des données de validation, puis fixé avant l'évaluation finale sur le jeu de test.

Un modèle ne doit être accepté que s'il respecte les critères définis.

Le seuil de 0.82 est donc un critère pédagogique de validation du F1-score, et non un seuil universel ni un seuil de probabilité de classification.

#### Question 4

**Que se passe-t-il si deux étudiants lancent le pipeline avec des params.yaml différents sans le versionner ?**

Les deux étudiants peuvent obtenir des modèles et des performances différents sans pouvoir identifier précisément l'origine des différences.

Le fichier `params.yaml` contient les paramètres utilisés par le pipeline, notamment les hyperparamètres du modèle et les paramètres de préparation des données.

Sans versionnement, il devient difficile de :

- Reproduire une expérimentation.
- Retrouver les paramètres utilisés précédemment.
- Comparer correctement les résultats.
- Identifier les modifications responsables d'une variation des performances.

La solution consiste à versionner `params.yaml` avec Git et à journaliser les paramètres utilisés dans MLflow à chaque exécution.

Cette pratique garantit une meilleure traçabilité des configurations.

#### Question 5

**Quelle étape du pipeline serait la plus coûteuse sur un vrai jeu de données, et que cela implique-t-il ?**

L'étape d'entraînement est souvent la plus coûteuse en temps de calcul et en ressources informatiques, notamment lorsque le jeu de données est volumineux ou que plusieurs configurations sont testées.

Cependant, selon le projet, la collecte, le nettoyage et la préparation des données peuvent également représenter une part importante du coût.

Cela implique de :

- Séparer les étapes du pipeline.
- Réutiliser les données intermédiaires déjà préparées.
- Éviter de relancer les étapes dont les entrées n'ont pas changé.
- Surveiller le temps d'exécution et la consommation des ressources.
- Utiliser des mécanismes de cache et des outils d'orchestration.

DVC permet notamment de rejouer uniquement les étapes affectées par une modification de leurs dépendances ou de leurs paramètres.

#### Question 6

**Avec stratify=df['fraude'], le F1 passe de 0,8636 à 0,7849. Le modèle est-il devenu moins bon ? Que mesure-t-on réellement ?**

Non, cette diminution du F1-score ne signifie pas nécessairement que l'algorithme est intrinsèquement devenu moins performant.

L'ajout de `stratify=df['fraude']` modifie la composition des jeux d'entraînement et de test afin de conserver approximativement les mêmes proportions de transactions frauduleuses et non frauduleuses que dans le jeu de données initial.

Les deux F1-scores de référence ont donc été calculés sur des jeux de test différents :

| Méthode de découpage | F1-score de référence |
| --- | ---: |
| Sans stratification | 0.8636 |
| Avec stratification | 0.7849 |

L'écart est de 0.0787, soit 7.87 points de pourcentage.

Le F1-score mesure la moyenne harmonique entre la précision et le rappel pour les prédictions réalisées sur un ensemble de test donné.

La différence observée peut provenir de la composition des ensembles d'entraînement et de test ainsi que de la difficulté des observations sélectionnées.

Le découpage stratifié permet de mieux respecter la distribution des classes, ce qui est particulièrement important pour un problème de détection de fraude où les classes sont déséquilibrées.

Pour comparer correctement deux modèles, il faut utiliser le même protocole d'évaluation et, idéalement, les mêmes données de test ou les mêmes partitions de validation croisée.

### Conclusion

Ce TP montre l'intérêt de structurer un projet de Machine Learning sous forme de pipeline reproductible.

La séparation des étapes, le versionnement des paramètres et le suivi des exécutions avec MLflow permettent d'améliorer la fiabilité, la traçabilité et la maintenance des expérimentations.

---

## TP03 — Enregistrer modèles et artefacts dans MLflow

### Questions du compte rendu

#### Question 1

**Citez trois éléments contenus dans le dossier model en plus du fichier sérialisé, et leur utilité.**

Le dossier du modèle enregistré par MLflow contient plusieurs fichiers nécessaires à son utilisation et à sa reproductibilité.

| Fichier | Utilité |
| --- | --- |
| MLmodel | Décrit le modèle, ses formats de chargement, ses métadonnées et sa signature lorsqu'elle est enregistrée. |
| requirements.txt | Contient les dépendances Python et leurs versions nécessaires à l'utilisation du modèle. |
| python_env.yaml | Décrit l'environnement Python nécessaire pour recréer un environnement compatible. |

Selon la configuration, MLflow peut également enregistrer un fichier `conda.yaml` et des exemples de données d'entrée.

Ces fichiers permettent de charger le modèle dans un autre environnement sans devoir connaître manuellement toutes ses dépendances.

Le modèle MLflow est donc un ensemble structuré et documenté, et non un simple fichier sérialisé.

#### Question 2

**Quelle est la différence entre une version et un alias ? Pourquoi le service d'inférence utilise-t-il un alias ?**

Une version identifie une instance particulière d'un modèle enregistré dans le Model Registry de MLflow.

Chaque nouvel enregistrement reçoit un numéro de version, par exemple :

- Version 1.
- Version 2.
- Version 3.

Un alias est un nom symbolique associé à une version particulière.

Par exemple, l'alias `production` désigne la version actuellement sélectionnée pour être utilisée en production.

Un chargement par numéro de version s'effectue avec :

`models:/fraude-tp1/1`

Un chargement par alias s'effectue avec :

`models:/fraude-tp1@production`

Le service d'inférence utilise un alias afin de pouvoir changer la version du modèle sans modifier son code.

Lorsqu'une nouvelle version est validée, l'équipe réaffecte l'alias `production` puis recharge le modèle dans le service.

Cette approche facilite les mises à jour et le retour à une version précédente en cas de problème.

#### Question 3

**Vous devez expliquer une décision prise il y a six mois. Quelles informations journalisées mobilisez-vous ?**

Pour expliquer une décision ancienne, il faut retrouver les informations relatives au modèle et à l'expérimentation correspondante.

Les principaux éléments nécessaires sont :

- Le Run ID de l'expérimentation MLflow.
- Le nom et le numéro de version du modèle utilisé.
- Les paramètres et hyperparamètres du modèle.
- Les métriques d'évaluation.
- La version du code source.
- La version du jeu de données.
- La signature et les dépendances du modèle.
- Les artefacts d'évaluation, comme la matrice de confusion.

Pour expliquer une prédiction individuelle, il faut également disposer des informations journalisées au moment de l'inférence :

- La date de la prédiction.
- Les données d'entrée utilisées.
- La version exacte du modèle ayant effectué la prédiction.
- Le résultat de la prédiction.
- Le score de probabilité et le seuil de décision, lorsqu'ils sont utilisés.

Les outils d'explicabilité comme SHAP et LIME peuvent ensuite aider à identifier les variables ayant influencé la décision.

Les informations personnelles doivent être conservées conformément aux règles de confidentialité et de sécurité.

MLflow facilite la traçabilité du modèle, mais ne journalise pas automatiquement toutes les prédictions individuelles du service d'inférence.

#### Question 4

**Pourquoi journaliser le commit Git et la version du jeu de données comme tags de l'exécution ?**

Le commit Git identifie précisément la version du code source utilisée lors de l'entraînement.

La version du jeu de données, identifiée notamment par son empreinte DVC, permet de retrouver les données utilisées lors de cette même expérimentation.

En journalisant ces deux informations sous forme de tags MLflow, il devient possible de :

- Retrouver le code correspondant à une expérimentation.
- Restaurer la version exacte des données.
- Identifier les modifications entre deux entraînements.
- Comparer les résultats dans des conditions reproductibles.
- Faciliter les audits et la maintenance.

Git versionne principalement le code et les configurations, DVC versionne les données et MLflow conserve les informations relatives aux expérimentations et aux modèles.

Ces trois outils sont complémentaires et permettent d'assurer une traçabilité complète du processus d'entraînement.

#### Question 5

**Quel est l'intérêt de la signature du modèle pour l'équipe qui développera l'API au TP10 ?**

La signature MLflow représente le contrat entre le modèle et les applications qui l'utilisent.

Elle décrit notamment les noms et les types des variables attendues en entrée ainsi que le format des résultats en sortie.

Dans notre projet de détection de fraude, les variables d'entrée sont :

| Variable | Description |
| --- | --- |
| montant | Montant de la transaction |
| anciennete | Ancienneté du client en mois |
| freq_24h | Nombre de transactions sur les dernières 24 heures |
| nuit | Indicateur de transaction nocturne |

Grâce à cette signature, l'équipe chargée de développer l'API peut connaître la structure des données attendues par le modèle.

Elle peut ainsi :

- Définir le schéma de validation des requêtes.
- Vérifier la présence des variables nécessaires.
- Contrôler les types de données.
- Réduire les erreurs lors des prédictions.
- Documenter le contrat entre le client et le service d'inférence.

Dans le TP10, FastAPI et Pydantic permettent de mettre en place cette validation au niveau de l'API.

Des contraintes métier supplémentaires doivent également être définies, par exemple vérifier que `nuit` vaut uniquement 0 ou 1.

La signature du modèle facilite donc l'intégration, la fiabilité et la maintenance du service d'inférence, sans remplacer entièrement la validation métier.

### Conclusion

Ce TP montre l'intérêt de MLflow pour enregistrer, documenter et versionner les modèles de Machine Learning ainsi que leurs artefacts.

Le Model Registry, les alias, les signatures et les métadonnées permettent de faciliter le passage de l'expérimentation à la production tout en garantissant une meilleure traçabilité et reproductibilité.

---

## TP04 — Versionnement des données avec DVC

### Questions du compte rendu

#### Question 1

**Pourquoi la taille du dépôt .git ne redescend-elle pas après suppression du gros fichier ?**

Git conserve l'historique des modifications apportées aux fichiers du projet.

Lorsqu'un fichier volumineux est ajouté puis supprimé dans un nouveau commit, il disparaît du répertoire de travail, mais ses anciennes versions restent présentes dans l'historique Git.

Les objets correspondants sont toujours conservés dans le dossier `.git`.

Par conséquent, la suppression du fichier ne suffit pas à réduire la taille du dépôt.

Pour supprimer réellement un fichier volumineux de l'historique, il faudrait réécrire les commits concernés, puis nettoyer les objets devenus inutilisés.

Cette opération doit être réalisée avec précaution, particulièrement lorsque le dépôt est partagé.

DVC permet d'éviter ce problème en conservant les données volumineuses en dehors de l'historique Git et en versionnant uniquement leurs métadonnées.

#### Question 2

**Que contient le fichier .dvc, et où se trouvent réellement les données ?**

Le fichier `.dvc` contient les métadonnées nécessaires pour identifier et retrouver une version particulière des données.

Dans notre projet, le fichier `data/transactions.csv.dvc` contient notamment :

- L'empreinte MD5 du fichier.
- La taille du fichier en octets.
- Le type d'empreinte utilisé.
- Le chemin du fichier de données.

Git versionne ce fichier de métadonnées, mais pas directement le contenu du CSV.

Les données sont conservées dans le répertoire de travail et dans le cache local de DVC. Elles peuvent également être transférées vers un stockage distant avec la commande `dvc push`.

Dans notre environnement Windows, nous avons configuré un stockage DVC local dans `C:\dvcstore`.

Les commandes principales sont :

| Commande | Rôle |
| --- | --- |
| dvc add | Ajouter un fichier au suivi DVC. |
| dvc push | Transférer les données vers le stockage distant configuré. |
| dvc pull | Récupérer les données depuis ce stockage. |
| dvc checkout | Restaurer les données correspondant aux métadonnées courantes. |

Cette organisation permet de versionner des fichiers volumineux sans augmenter inutilement la taille du dépôt Git.

#### Question 3

**Un collègue lance git checkout v1 mais oublie dvc checkout. Que risque-t-il concrètement ?**

La commande `git checkout v1` restaure le code source et les fichiers de métadonnées DVC correspondant à la version Git sélectionnée.

Cependant, en l'absence d'un mécanisme automatique de synchronisation, elle ne garantit pas que le contenu réel des données soit restauré.

Le collègue risque donc d'utiliser un ancien code source avec une version plus récente des données.

Cela peut provoquer :

- Des résultats incohérents.
- Des performances différentes.
- Des erreurs liées à la structure des données.
- Une impossibilité de reproduire les expérimentations précédentes.
- Un entraînement effectué avec une version inattendue du dataset.

La procédure correcte consiste à exécuter :

    git checkout v1
    dvc checkout

Si les données nécessaires ne sont pas présentes dans le cache local, il faut les récupérer depuis le stockage DVC configuré avec :

    dvc pull

Git et DVC doivent ainsi être synchronisés pour garantir la cohérence entre le code source et les données.

#### Question 4

**Vous modifiez uniquement max_depth. Pourquoi l'étape de préparation n'est-elle pas rejouée ?**

DVC utilise un graphe de dépendances pour organiser les différentes étapes du pipeline.

Le fichier `dvc.yaml` décrit notamment les commandes, les dépendances, les paramètres et les sorties de chaque étape.

Le fichier `dvc.lock` conserve les informations relatives aux dépendances, aux paramètres et aux sorties de la dernière exécution du pipeline.

Lorsque le paramètre `max_depth` est modifié, seule la configuration de l'entraînement du modèle est directement affectée.

Les données sources et les paramètres de préparation restent inchangés.

DVC peut donc réutiliser les données déjà préparées et relancer uniquement l'entraînement ainsi que les étapes suivantes affectées par les nouvelles sorties.

La commande utilisée est :

    dvc repro

Cette approche présente plusieurs avantages :

- Réduction du temps d'exécution.
- Réutilisation des résultats intermédiaires.
- Économie de ressources informatiques.
- Automatisation des dépendances.
- Amélioration de la reproductibilité.

Cette optimisation suppose que les dépendances et les paramètres de chaque étape soient correctement déclarés dans `dvc.yaml`.

#### Question 5

**DVC et MLflow se recouvrent-ils ? Précisez ce que chacun apporte et pourquoi on utilise les deux.**

DVC et MLflow possèdent certaines fonctionnalités complémentaires, mais leurs objectifs principaux sont différents.

| Critère | DVC | MLflow |
| --- | --- | --- |
| Objectif principal | Versionnement des données et reproductibilité des pipelines | Suivi des expérimentations et gestion des modèles |
| Données | Gestion des versions de fichiers et datasets | Journalisation des références et informations relatives aux données |
| Paramètres | Versionnement des configurations avec Git | Journalisation des paramètres par exécution |
| Métriques | Suivi et comparaison des métriques versionnées | Suivi et comparaison des métriques des expérimentations |
| Pipeline | Gestion des dépendances et reproduction des étapes | Suivi des exécutions et organisation des expériences |
| Modèles | Suivi des fichiers de modèles | Model Registry, versions et alias |
| Stockage | Cache local et stockage distant DVC | Backend de suivi et stockage des artefacts |

DVC permet de retrouver les fichiers exacts utilisés pendant une expérimentation et de reproduire les étapes du pipeline.

MLflow permet de comparer les expérimentations, de consulter les métriques, de conserver les artefacts et de sélectionner les modèles destinés à la production.

Git complète ces outils en versionnant le code source et les fichiers de configuration.

L'utilisation conjointe de Git, DVC et MLflow garantit une meilleure traçabilité du processus de Machine Learning.

Elle permet de répondre aux questions suivantes :

- Quel code a été utilisé ?
- Quelle version des données a été utilisée ?
- Quels paramètres ont été sélectionnés ?
- Quels résultats ont été obtenus ?
- Quel modèle a été enregistré et déployé ?

### Conclusion

Ce TP montre l'importance du versionnement des données dans une démarche MLOps.

DVC permet de gérer efficacement les fichiers volumineux, de restaurer différentes versions des datasets et de reproduire les étapes d'un pipeline.

Son intégration avec Git et MLflow facilite la collaboration, la reproductibilité et la traçabilité des projets de Machine Learning.

---

## TP04 bis — Prendre en main Git et ses équivalents DVC

### Questions du compte rendu

#### Question 1

**Nommez les quatre zones de Git. Pour chaque commande de l'étape 2 (git add, git commit) et de l'étape 9 (git push, git pull), indiquez de quelle zone vers quelle zone elle déplace les fichiers.**

Git repose sur quatre zones principales :

1. Le répertoire de travail (Working Directory).
2. La zone d'indexation (Staging Area).
3. Le dépôt local (Local Repository).
4. Le dépôt distant (Remote Repository).

| Commande | Zone de départ | Zone de destination |
| --- | --- | --- |
| git add | Répertoire de travail | Zone d'indexation |
| git commit | Zone d'indexation | Dépôt local |
| git push | Dépôt local | Dépôt distant |
| git pull | Dépôt distant | Dépôt local et répertoire de travail |

La commande `git add` prépare les modifications pour le prochain commit.

La commande `git commit` enregistre un instantané des modifications indexées dans l'historique local.

La commande `git push` publie les commits locaux sur le dépôt distant.

La commande `git pull` récupère les modifications distantes puis les intègre dans la branche locale.

Cette organisation permet de contrôler précisément les modifications enregistrées et partagées.

#### Question 2

**Pourquoi data/ disparaît-il de git status après la création de .gitignore ? Donnez deux raisons de ne jamais commiter data/transactions.csv dans Git.**

Le fichier `.gitignore` permet de définir les fichiers et dossiers non suivis que Git doit ignorer.

Lorsque le dossier `data/` est ajouté à ce fichier, Git ne présente plus ses fichiers non suivis dans la sortie de `git status`.

Cela ne signifie pas que les fichiers sont supprimés. Ils restent présents sur le disque.

Deux raisons principales justifient de ne pas enregistrer directement `data/transactions.csv` dans Git :

1. Les différentes versions d'un fichier volumineux augmentent progressivement la taille de l'historique Git.
2. Les données peuvent évoluer fréquemment, ce qui rend le clonage et le partage du projet moins efficaces.

DVC permet de suivre les versions des données sans stocker leur contenu directement dans Git.

Il faut également noter que `.gitignore` ne retire pas automatiquement un fichier déjà suivi par Git.

#### Question 3

**À l'étape 4, git diff est vide juste après git add. Le changement est-il perdu ? Où est-il, et quelle commande le montre ?**

Non, le changement n'est pas perdu.

La commande `git diff` compare normalement le répertoire de travail à la zone d'indexation.

Après `git add`, les modifications sont déjà présentes dans l'index. Il n'existe donc plus de différence entre le fichier de travail et sa version indexée.

La commande suivante permet de visualiser les modifications préparées pour le prochain commit :

    git diff --cached

La commande équivalente est :

    git diff --staged

Ces commandes comparent la zone d'indexation au dernier commit.

Les modifications sont donc toujours présentes et prêtes à être enregistrées.

#### Question 4

**Comparez git restore et git revert : que modifie chacune, laquelle peut faire perdre du travail, laquelle utiliser sur un commit déjà poussé ?**

| Commande | Fonctionnement |
| --- | --- |
| git restore | Restaure le contenu d'un fichier dans le répertoire de travail ou dans l'index, selon les options utilisées. |
| git revert | Crée un nouveau commit qui annule les modifications introduites par un commit précédent. |

La commande `git restore` peut faire perdre des modifications locales non enregistrées si elle remplace leur contenu.

La commande `git revert` conserve l'historique existant et ajoute un nouveau commit d'annulation.

Pour annuler un commit déjà publié sur une branche partagée, il est préférable d'utiliser `git revert`.

Cette commande évite de réécrire l'historique partagé et permet aux autres collaborateurs de récupérer normalement le nouveau commit.

#### Question 5

**Que signifie HEAD detached at v1 ? Comment en sortir, et que faudrait-il faire pour y créer de nouveaux commits sans les perdre ?**

L'état `HEAD detached at v1` signifie que HEAD pointe directement vers le commit associé au tag `v1`, au lieu de pointer vers une branche.

Cela permet de consulter une ancienne version du projet sans modifier la branche principale.

Pour revenir vers la branche principale de l'atelier Git :

    git switch main

Si l'on souhaite effectuer des modifications et créer des commits à partir du tag `v1`, il faut créer une nouvelle branche :

    git switch -c essai-v1

Les nouveaux commits seront alors associés à cette branche et resteront accessibles.

Sans branche, les nouveaux commits risquent de ne plus être référencés lorsque l'on quitte l'état détaché.

#### Question 6

**Pourquoi la fusion de l'étape 7 est-elle un fast-forward alors que celle de l'étape 8 crée un commit de fusion à deux parents ? Appuyez-vous sur la sortie de git log --graph.**

À l'étape 7, la branche `main` n'a pas reçu de nouveau commit pendant le développement de la branche `essai-profondeur-14`.

La branche principale est donc un ancêtre direct de la branche expérimentale.

Git peut simplement déplacer le pointeur de `main` vers le dernier commit de la branche expérimentale.

Cette opération est appelée une fusion fast-forward.

Schéma représentatif :

    A --- B --- C (essai-profondeur-14)
          ^
         main

Après la fusion :

    A --- B --- C (main)

Aucun commit de fusion supplémentaire n'est nécessaire.

À l'étape 8, les branches `main` et `essai-a` ont évolué indépendamment depuis un ancêtre commun.

La branche `main` modifie la profondeur du modèle à 12, tandis que la branche `essai-a` la modifie à 8.

Comme les deux branches modifient la même ligne du fichier `train.py`, un conflit doit être résolu.

Après sa résolution, Git crée un commit de fusion possédant deux parents.

Schéma représentatif :

    A --- B --- C --- M (main)
           \        /
            D ------ (essai-a)

La sortie de `git log --graph` montre une divergence suivie d'une convergence des branches.

Contrairement au fast-forward, cette fusion conserve les deux historiques de développement.

Ces schémas représentent les situations décrites dans l'énoncé et ne constituent pas une copie des identifiants de nos commits locaux.

#### Question 7

**Expliquez le message ! [rejected] ... (fetch first) et la bonne procédure pour s'en sortir. Pourquoi git push --force est-il dangereux sur une branche partagée ?**

Ce message indique que le dépôt distant contient des commits que le dépôt local ne possède pas encore.

Git refuse le push afin d'éviter d'écraser les modifications publiées par un autre collaborateur.

La procédure consiste à récupérer puis intégrer les modifications distantes avant de publier les modifications locales.

Par exemple :

    git pull --rebase origin main

En cas de conflit, il faut résoudre les fichiers concernés, puis poursuivre le rebase :

    git add <fichier>
    git rebase --continue

Enfin, il est possible de publier les commits :

    git push origin main

Une fusion classique avec `git pull --no-rebase` constitue également une solution.

La commande `git push --force` est dangereuse sur une branche partagée, car elle peut remplacer l'historique distant et rendre des commits d'autres collaborateurs inaccessibles depuis cette branche.

Il est donc préférable de synchroniser les historiques plutôt que de forcer la publication.

#### Question 8

**Après git clone, le collègue n'a pas de dossier data/. Pourquoi ? Quelles deux commandes lui redonnent le jeu de données, et que prouve la comparaison des empreintes MD5 ?**

Le dossier `data/` n'est pas présent après le clonage initial, car les fichiers de données ont été exclus du suivi Git.

Une fois les données placées sous DVC et les fichiers de métadonnées publiés, le collègue exécute :

    git pull
    dvc pull

La commande `git pull` récupère les nouveaux fichiers de métadonnées DVC ainsi que la configuration du stockage.

La commande `dvc pull` récupère le contenu réel des données puis le restaure dans le répertoire de travail.

Le fichier `transactions.csv` redevient alors disponible.

Sous Windows, son empreinte peut être calculée avec :

    Get-FileHash data/transactions.csv -Algorithm MD5

La comparaison de cette empreinte avec celle enregistrée dans le fichier `.dvc` permet de vérifier que les données récupérées correspondent à la version attendue.

Une empreinte identique constitue une vérification d'intégrité adaptée à cet exercice de versionnement.

#### Question 9

**Il n'existe pas de dvc commit au sens de git commit. Qui enregistre la version des données dans l'historique, et sous quelle forme ?**

C'est Git qui enregistre la version des données dans l'historique du projet.

La commande `dvc add` prépare le suivi des données en générant ou en mettant à jour un fichier de métadonnées `.dvc`.

Par exemple :

    dvc add data/transactions.csv

Git enregistre ensuite ce fichier dans son historique :

    git add data/transactions.csv.dvc
    git commit -m "Versionnement des donnees"

Le fichier `.dvc` contient notamment l'empreinte et le chemin des données.

Pour un pipeline DVC, les informations de version sont également enregistrées dans `dvc.lock`.

DVC conserve le contenu réel des données dans son cache et éventuellement dans un stockage distant.

La commande `dvc commit` existe, mais elle sert à enregistrer les contenus suivis dans le cache et à actualiser leurs métadonnées. Elle ne crée pas un commit dans l'historique Git.

Git et DVC assurent donc ensemble le versionnement des données.

#### Question 10

**Complétez le tableau de correspondance Git - DVC de l'étape 10.**

| Commande Git | Équivalent DVC | Explication |
| --- | --- | --- |
| git init | dvc init | Initialiser le suivi du projet avec DVC. |
| git config | dvc config | Configurer les options du projet. |
| git status | dvc status | Identifier les modifications des données et du pipeline. |
| git add | dvc add | Placer les fichiers de données sous le suivi DVC. |
| git commit | Délégué à Git | Enregistrer les fichiers de métadonnées dans l'historique. |
| git log | Délégué à Git | Consulter l'historique des versions. |
| git diff | dvc diff | Comparer les versions des données. |
| git restore | dvc checkout | Restaurer les données désignées par les métadonnées courantes. |
| git switch v1 | git switch --detach v1 puis dvc checkout | Restaurer le code et les données associés au tag. |
| git revert | git revert puis dvc checkout | Annuler un commit et restaurer les données correspondantes. |
| git tag | Délégué à Git | Identifier une version du projet et de ses données. |
| git switch -c / git merge | dvc exp run, dvc exp apply, dvc exp branch / Git | Gérer les expériences DVC et les intégrer au travail. La fusion des branches reste gérée par Git. |
| git remote add | dvc remote add | Déclarer un stockage distant. |
| git push | dvc push | Transférer les contenus de données vers le stockage distant. |
| git clone | git clone puis dvc pull | Récupérer le dépôt Git et les données. |
| git fetch | dvc fetch | Télécharger les données dans le cache local. |
| git pull | dvc pull | Télécharger et restaurer les données. |
| git rm / git mv | dvc remove / dvc move | Retirer un suivi ou déplacer un fichier suivi par DVC. |

Ces correspondances sont fonctionnelles et ne signifient pas que Git et DVC possèdent exactement les mêmes mécanismes.

Git gère principalement l'historique du code et des métadonnées, tandis que DVC gère le contenu des données ainsi que les dépendances des pipelines.

### Conclusion

Ce TP permet de comprendre les mécanismes fondamentaux de Git, notamment les commits, les branches, les fusions, les conflits et la collaboration avec un dépôt distant.

L'association avec DVC permet d'étendre ces pratiques au versionnement des données et à la gestion des expérimentations de Machine Learning.

Git et DVC constituent ainsi deux outils complémentaires pour assurer la collaboration, la traçabilité et la reproductibilité dans une démarche MLOps.

---

## TP05 — Explorer les plateformes AutoML et Low-code

### Questions du compte rendu

#### Question 1

**Dans Orange, le kNN obtient 0,904 d'exactitude (CA) mais 0,478 de F1. Expliquez cet écart, puis pourquoi la normalisation le fait passer à 0,780.**

L'exactitude, également appelée Classification Accuracy (CA), représente la proportion totale de prédictions correctes.

Cependant, dans notre problème de détection de fraude, les transactions frauduleuses sont minoritaires.

Un modèle peut donc obtenir une exactitude élevée en prédisant correctement la majorité des transactions normales, tout en détectant mal les transactions frauduleuses.

Le F1-score est la moyenne harmonique de la précision et du rappel. Lorsqu'il est calculé pour la classe positive, il permet de mieux évaluer la capacité du modèle à détecter les fraudes.

Les résultats de référence de l'énoncé sont :

| Configuration | Exactitude | F1-score |
| --- | ---: | ---: |
| kNN avant normalisation | 0.904 | 0.478 |
| kNN après normalisation | Non précisée | 0.780 |

L'algorithme kNN repose sur le calcul des distances entre les observations.

Avant la normalisation, la variable `montant` peut dominer les calculs de distance, car ses valeurs sont beaucoup plus grandes que celles des autres variables.

La normalisation permet de placer les variables sur des échelles comparables et de réduire cette domination.

Le modèle peut ainsi mieux utiliser les différentes caractéristiques des transactions.

Le F1-score augmente de 0.302, soit 30.2 points de pourcentage.

Cette amélioration montre l'importance du prétraitement des données pour les algorithmes fondés sur les distances.

#### Question 2

**Sans Replicable training, le F1 de la forêt aléatoire change d'une exécution à l'autre. Pourquoi est-ce un problème en MLOps ? Citez le réglage équivalent dans KNIME et dans scikit-learn / FLAML.**

La forêt aléatoire utilise des mécanismes aléatoires lors de l'entraînement, notamment pour sélectionner les observations et les variables utilisées dans les arbres.

Sans graine aléatoire fixe, plusieurs entraînements réalisés avec les mêmes données et les mêmes hyperparamètres peuvent produire des résultats différents.

Cela représente un problème en MLOps, car il devient difficile de :

- Reproduire exactement les expérimentations.
- Comparer objectivement les configurations.
- Identifier la cause d'une variation des performances.
- Auditer les modèles.
- Valider une nouvelle version avant son déploiement.

Les réglages équivalents sont :

| Outil | Réglage |
| --- | --- |
| Orange | Replicable training |
| KNIME | Fixation de la graine aléatoire dans les noeuds concernés |
| Scikit-learn | random_state=42 |
| FLAML | seed=42 |

Il faut également fixer les graines utilisées pour le découpage des données.

La fixation des graines améliore la reproductibilité, mais elle doit être accompagnée du versionnement des données, du code et des dépendances.

#### Question 3

**Matrice du Gradient Boosting (Orange) : 29 fraudes manquées, 15 fausses alertes. Laquelle de ces erreurs coûte le plus cher à une banque ? Quel réglage permettrait de déplacer l'équilibre ?**

Les deux types d'erreurs sont :

| Type d'erreur | Nombre | Conséquence |
| --- | ---: | --- |
| Faux négatifs | 29 | Transactions frauduleuses non détectées |
| Faux positifs | 15 | Transactions légitimes signalées comme frauduleuses |

Dans de nombreux contextes bancaires, les faux négatifs peuvent coûter plus cher, car une fraude non détectée peut provoquer une perte financière directe.

Cependant, les faux positifs ont également un coût : blocage de transactions légitimes, insatisfaction des clients et augmentation du nombre de vérifications manuelles.

Le coût réel dépend notamment du montant des transactions et des procédures de la banque.

Pour réduire les faux négatifs, il est possible de diminuer le seuil de décision de classification.

Par exemple, passer d'un seuil de 0.50 à un seuil de 0.35 rend le modèle plus sensible aux transactions suspectes.

Cela peut augmenter le rappel, mais également le nombre de fausses alertes.

Le seuil optimal doit être sélectionné à partir des données de validation, en étudiant notamment :

- La précision.
- Le rappel.
- Le F1-score.
- La matrice de confusion.
- Le coût métier des erreurs.

Il est également possible d'ajuster le poids des classes pendant l'entraînement.

#### Question 4

**Pourquoi KNIME exige-t-il le noeud Number to String ? Quel est le geste équivalent dans Orange, et que se passe-t-il si on l'oublie ?**

Dans notre dataset, la variable cible `fraude` est initialement représentée par les valeurs numériques 0 et 1.

Cependant, ces valeurs représentent des catégories :

- 0 : transaction normale.
- 1 : transaction frauduleuse.

Dans KNIME, les noeuds de classification utilisés dans ce TP nécessitent une variable cible catégorielle compatible.

Le noeud `Number to String` permet de convertir les valeurs numériques de la variable `fraude` en catégories textuelles.

Dans Orange, le geste équivalent consiste à utiliser le widget `Edit Domain` pour définir la variable `fraude` comme catégorielle, puis à vérifier qu'elle est définie comme cible.

| Outil | Opération |
| --- | --- |
| KNIME | Number to String sur la colonne fraude |
| Orange | Edit Domain : type catégoriel et définition de la cible |
| Scikit-learn | Utilisation d'un classificateur avec les étiquettes 0 et 1 |

Si cette conversion est oubliée dans Orange ou KNIME, la variable peut être interprétée comme une valeur continue.

Certains algorithmes de classification deviennent alors indisponibles ou incompatibles avec la cible.

Le problème pourrait également être traité par erreur comme une régression.

Cette étape permet donc de garantir que le workflow réalise bien une classification binaire.

#### Question 5

**Comparez le composant AutoML de KNIME et FLAML : qu'est-ce qui est automatisé, qu'est-ce qui reste à votre charge, et quelle trace de la recherche chacun laisse-t-il ?**

Le composant AutoML de KNIME et FLAML permettent d'automatiser la recherche d'un modèle performant.

| Critère | KNIME AutoML | FLAML |
| --- | --- | --- |
| Interface | Graphique, basée sur des noeuds | Code Python |
| Sélection des algorithmes | Automatique parmi les algorithmes autorisés | Automatique parmi les estimateurs configurés |
| Optimisation des hyperparamètres | Automatique | Automatique |
| Critère de recherche | Métrique sélectionnée | Métrique définie dans la configuration |
| Budget de recherche | Configuration du composant | time_budget |
| Résultats | Vue comparative des modèles | Meilleure configuration, scores et journal |
| Export | Workflow KNIME | Modèle Python ou MLflow |
| Traçabilité | Workflow et résultats du composant | Fichier de log et expérimentations MLflow si configurées |

Ces outils automatisent principalement :

- La comparaison de plusieurs algorithmes.
- La recherche des hyperparamètres.
- L'évaluation des configurations.
- La sélection d'un modèle performant.

Cependant, certaines tâches restent à la charge du Data Scientist :

- Définir le problème métier.
- Préparer et nettoyer les données.
- Sélectionner la variable cible.
- Choisir une métrique adaptée.
- Éviter les fuites de données.
- Valider les résultats.
- Contrôler l'équité et l'explicabilité.
- Organiser le déploiement en production.

KNIME conserve le workflow graphique, ses configurations et les résultats de sa recherche.

FLAML fournit les meilleures configurations et peut conserver l'historique de recherche dans `reports/flaml.log`.

L'intégration de FLAML avec MLflow permet de compléter cette traçabilité en enregistrant les expérimentations, les métriques et les modèles.

#### Question 6

**Comment versionneriez-vous fraude-tp5.ows, tp5-fraude.knwf et fraude-gb.pkcls (TP 4 et 4 bis) ? Que manque-t-il à Orange et à KNIME Analytics Platform pour servir le modèle en production ?**

Les fichiers produits par les plateformes Low-code doivent également être versionnés.

| Fichier | Description | Versionnement recommandé |
| --- | --- | --- |
| workflows/fraude-tp5.ows | Workflow Orange | Git |
| tp5-fraude.knwf | Workflow KNIME exporté | Git si sa taille est raisonnable, sinon DVC |
| models/fraude-gb.pkcls | Modèle Orange sérialisé | DVC |

Les fichiers de workflow doivent être associés à la version du dataset utilisé, aux paramètres et aux versions des outils.

Un modèle sérialisé volumineux peut être suivi avec DVC, tandis que son fichier de métadonnées est enregistré dans Git.

En complément, MLflow peut conserver les métriques et les artefacts associés aux différentes expérimentations.

Orange permet de construire, entraîner et exporter des modèles, mais il ne fournit pas dans ce TP un service de production complet.

Pour déployer un modèle Orange, il faut notamment :

- Charger le modèle exporté depuis Python.
- Créer une API d'inférence.
- Valider les données d'entrée.
- Sécuriser les requêtes.
- Surveiller les performances.

KNIME Analytics Platform permet de construire et d'exécuter localement des workflows.

Pour exposer et administrer les workflows sous forme de services de production gérés, KNIME propose notamment KNIME Business Hub.

Une infrastructure complémentaire peut également être développée pour industrialiser l'exécution des workflows.

Les plateformes Low-code simplifient donc la conception des modèles, mais la mise en production nécessite une couche supplémentaire de déploiement, de sécurité et de supervision.

#### Question 7

**Le réglage manuel (0,8669) et FLAML (0,8636) battent Orange et KNIME sur ce jeu. Cela remet-il en cause l'intérêt du Low-code ? Pour quel public et quel usage le recommanderiez-vous ?**

Non, ces résultats ne remettent pas en cause l'intérêt des plateformes Low-code.

Les scores de référence indiqués dans l'énoncé sont :

| Approche | F1-score de référence |
| --- | ---: |
| Réglage manuel | 0.8669 |
| FLAML | 0.8636 |
| Orange - Gradient Boosting | 0.837 |
| KNIME | Selon le modèle sélectionné |

Le réglage manuel et FLAML offrent davantage de possibilités de personnalisation et d'intégration avec des outils MLOps.

Cependant, les performances ne constituent pas le seul critère de sélection.

De plus, l'énoncé précise que les protocoles de découpage ne sont pas strictement identiques entre FLAML, Orange et KNIME.

Il faut donc éviter de conclure définitivement à la supériorité d'un outil sans utiliser les mêmes partitions et le même protocole d'évaluation.

Le Low-code présente plusieurs avantages :

- Rapidité de prototypage.
- Accessibilité pour les utilisateurs non programmeurs.
- Visualisation claire des workflows.
- Facilité d'apprentissage.
- Réduction du temps de développement.
- Expérimentation rapide de plusieurs algorithmes.

| Public | Approche recommandée | Utilisation |
| --- | --- | --- |
| Étudiants débutants | Orange | Apprentissage des concepts de Machine Learning |
| Analystes métier | Orange ou KNIME | Exploration et prototypage |
| Data Analysts | KNIME | Préparation et automatisation des workflows |
| Data Scientists | FLAML | Recherche automatisée et personnalisable |
| ML Engineers | Python, FLAML et MLflow | Industrialisation et déploiement |

Le Low-code est donc particulièrement adapté à l'apprentissage, à l'exploration des données et à la validation rapide d'une idée.

Pour les systèmes de production complexes, les approches fondées sur Python et les outils MLOps offrent généralement davantage de contrôle et de flexibilité.

### Conclusion

Ce TP montre que les plateformes AutoML et Low-code permettent d'accélérer la création et la comparaison des modèles de Machine Learning.

Orange facilite l'apprentissage et le prototypage, KNIME permet de construire des workflows graphiques et FLAML automatise la recherche de modèles performants avec Python.

Le choix d'un outil dépend non seulement du F1-score, mais également de la reproductibilité, du coût, de l'explicabilité, du temps de développement et des contraintes de déploiement.

Les résultats numériques cités comme références proviennent de l'énoncé du professeur et doivent être distingués des résultats mesurés localement.

---

## TP06 — Créer et déployer un modèle via une plateforme AutoML

### Questions du compte rendu

#### Question 1

**Le modèle retenu par H2O est un Stacked Ensemble. Qu'est-ce que c'est, et qu'est-ce que cela change pour expliquer une décision à un client dont la carte a été bloquée ?**

Un Stacked Ensemble est une méthode d'apprentissage automatique qui combine les prédictions de plusieurs modèles à l'aide d'un modèle supplémentaire appelé méta-modèle.

H2O AutoML entraîne et compare plusieurs familles d'algorithmes, notamment :

- Random Forest.
- Gradient Boosting Machine.
- XGBoost.
- Generalized Linear Model.

Les prédictions des modèles de base sont ensuite utilisées comme entrées du méta-modèle.

Le fonctionnement peut être représenté ainsi :

    Données de la transaction
                |
        Modèles de base
                |
    Prédictions intermédiaires
                |
          Méta-modèle
                |
        Prédiction finale

Cette approche permet de combiner les points forts de plusieurs algorithmes et peut améliorer la performance globale.

Cependant, elle rend l'explication d'une décision individuelle plus complexe.

Lorsqu'une carte bancaire est bloquée, il ne suffit pas nécessairement d'examiner un seul arbre ou un seul coefficient pour justifier la décision.

Il faut analyser la contribution des variables et comprendre comment les résultats des différents modèles influencent la prédiction finale.

Des techniques d'explicabilité compatibles avec le modèle, comme certaines méthodes SHAP ou LIME appliquées aux prédictions, peuvent aider à expliquer cette décision.

Une méthode plus simple et légèrement moins performante peut donc être préférable lorsque la transparence constitue une priorité métier.

#### Question 2

**Pourquoi avoir fixé max_models, seed et exclu Deep Learning ? Qu'aurait-on perdu avec max_runtime_secs=60 ?**

Dans ce TP, H2O AutoML est configuré avec les paramètres suivants :

| Paramètre | Valeur | Utilité |
| --- | --- | --- |
| max_models | 10 | Limiter le nombre de modèles de base entraînés |
| seed | 42 | Fixer la graine aléatoire |
| exclude_algos | DeepLearning | Exclure un algorithme non reproductible par défaut |
| sort_metric | AUC | Classer les modèles selon leur performance ROC AUC |

La limitation du nombre de modèles permet de disposer d'un budget de recherche plus stable et comparable entre plusieurs exécutions.

La graine aléatoire améliore la reproductibilité des entraînements.

Deep Learning est exclu car son fonctionnement peut introduire des variations supplémentaires entre les exécutions et nécessiter davantage de ressources.

Avec `max_runtime_secs=60`, la recherche serait arrêtée après un budget temporel de 60 secondes.

Le nombre de modèles entraînés pourrait alors varier en fonction :

- De la puissance du processeur.
- De la mémoire disponible.
- De la charge de la machine.
- Du temps nécessaire à chaque entraînement.

Deux ordinateurs exécutant exactement le même script pourraient donc explorer des configurations différentes.

Le budget en nombre de modèles facilite la comparaison des expérimentations, même si la reproductibilité dépend également des versions logicielles, des données et de l'environnement matériel.

#### Question 3

**La latence du modèle H2O est environ 50 fois celle du modèle FLAML pour la même décision. D'où vient cet écart ? Quel modèle choisiriez-vous pour autoriser un paiement en temps réel ?**

Dans l'architecture utilisée au TP06, le service H2O s'appuie sur plusieurs composants.

Le chemin d'une requête est approximativement :

    Client HTTP
        |
    API MLflow
        |
    Client Python H2O
        |
    Serveur H2O Java
        |
    Modèle Stacked Ensemble

Pour FLAML, le chemin est plus direct :

    Client HTTP
        |
    API MLflow
        |
    Modèle LightGBM chargé en Python

L'écart de latence s'explique notamment par :

- Les communications supplémentaires entre Python et le serveur H2O.
- La conversion des données en H2OFrame.
- Le transfert des résultats entre les composants.
- La complexité du Stacked Ensemble, qui combine plusieurs modèles.
- Le coût de prédiction et de traitement des données.

Les mesures de référence du professeur sont :

| Modèle | Latence médiane de référence |
| --- | ---: |
| H2O AutoML | 260 à 450 ms |
| FLAML | 6 à 8 ms |

Le rapport annoncé dans l'énoncé est donc un ordre de grandeur et non une valeur constante.

Pour autoriser un paiement en temps réel, je privilégierais FLAML avec LightGBM si ses performances de détection respectent les exigences métier.

Sa latence plus faible et son architecture plus légère facilitent son utilisation dans une application nécessitant une réponse rapide.

Il faut cependant également vérifier le rappel des fraudes, la précision, les latences p95 et p99 ainsi que la stabilité du service sous charge.

#### Question 4

**À l'étape 7, que révèle le message Object ... not found sur l'architecture du service H2O ? Comment détecteriez-vous automatiquement cette panne (TP 7) ?**

Le message indique que le modèle recherché n'est plus présent dans la mémoire du serveur H2O.

Dans l'architecture utilisée au TP06, MLflow charge le modèle enregistré dans le serveur H2O.

Lorsque le serveur H2O est arrêté puis redémarré, les objets précédemment conservés en mémoire disparaissent.

Le service d'inférence MLflow peut rester accessible tout en étant incapable d'effectuer une prédiction, car sa référence vers le modèle H2O n'est plus valide.

Cette situation met en évidence la dépendance du service MLflow envers le serveur H2O.

Le service FLAML n'est pas affecté par cette panne, puisqu'il ne dépend pas de H2O.

Pour détecter automatiquement cette situation, il est possible de mettre en place :

- Une surveillance périodique du serveur H2O.
- Un contrôle de disponibilité du service MLflow.
- Une requête de prédiction de test.
- Une vérification du code HTTP et du contenu de la réponse.
- Une alerte automatique en cas d'échec.

Dans le TP07, Prefect peut orchestrer ces vérifications et afficher les échecs dans son interface.

Node-RED peut également effectuer des requêtes HTTP périodiques et déclencher une notification lorsqu'une prédiction échoue.

Un simple contrôle de disponibilité HTTP n'est pas suffisant : il faut vérifier que le modèle est réellement capable de produire une prédiction.

Pour rétablir le service, il faut recharger le modèle dans le serveur H2O, par exemple en redémarrant le service d'inférence MLflow.

#### Question 5

**Le réglage manuel du TP 3 a le meilleur F1. Quel modèle déploieriez-vous en production, et sur quels critères autres que le F1 ?**

Les résultats de référence sont :

| Critère | Random Forest manuel | H2O AutoML | FLAML |
| --- | --- | --- | --- |
| F1-score | 0.8669 | 0.8464 | 0.8359 |
| Modèle | Random Forest | Stacked Ensemble | LightGBM |
| Taille indicative | 7.8 Mo | 4.7 Mo | 44 Ko |
| Dépendances | Python | Python et serveur H2O Java | Python |
| Complexité du service | Modérée | Plus élevée | Faible |
| Explicabilité | Possible avec SHAP et LIME | Plus complexe | Possible avec SHAP |

Le modèle Random Forest obtient le meilleur F1-score parmi les résultats de référence.

Cependant, le choix d'un modèle destiné à la production doit également prendre en compte :

- La latence de prédiction.
- Le débit maximal.
- La consommation de mémoire.
- La taille du modèle.
- Le coût des erreurs.
- La disponibilité du service.
- La facilité de maintenance.
- Les dépendances techniques.
- La sécurité.
- L'explicabilité.
- La reproductibilité.

Pour un service bancaire nécessitant des prédictions en temps réel, je privilégierais FLAML avec LightGBM si ses performances respectent les exigences de détection des fraudes.

Le modèle est léger et ne nécessite pas de serveur H2O supplémentaire.

Toutefois, Random Forest reste un candidat important grâce à son meilleur F1-score.

Une comparaison des latences et des performances métier sur un protocole identique est nécessaire avant de sélectionner définitivement le modèle.

Les tailles mentionnées sont celles de référence de l'énoncé et correspondent à des formats d'export qui ne sont pas strictement identiques.

#### Question 6

**Que faut-il conserver pour pouvoir reconstruire à l'identique le modèle H2O dans deux ans ?**

Pour reconstruire le modèle H2O dans les mêmes conditions, il est nécessaire de conserver l'ensemble des informations relatives à son entraînement.

| Élément | Information à conserver |
| --- | --- |
| Code source | Script src/h2o_automl.py et commit Git |
| Données | Version exacte du dataset suivie avec DVC |
| Configuration | Hyperparamètres et paramètres AutoML |
| Graine aléatoire | seed=42 |
| Découpage | test_size=0.25 et random_state=42 |
| Budget de recherche | max_models=10 |
| Algorithmes exclus | DeepLearning |
| Métrique de classement | AUC |
| Environnement | Versions exactes de Python, H2O et Java |
| Dépendances | requirements.txt et fichiers d'environnement |
| Modèle | Artefacts du modèle enregistré dans MLflow |
| Expérimentation | Run ID, métriques et métadonnées |

Il est également recommandé de conserver :

- La version du système d'exploitation.
- Les caractéristiques de l'environnement d'exécution.
- La configuration du serveur H2O.
- Les résultats du leaderboard AutoML.
- Les informations relatives aux modèles composant le Stacked Ensemble.

Une image Docker versionnée peut faciliter la reconstruction d'un environnement compatible.

Le format binaire du modèle H2O dépend de sa version logicielle. Il est donc particulièrement important de conserver les versions exactes d'H2O et de Java nécessaires à son chargement.

Pour retrouver exactement le modèle déjà entraîné, la solution la plus fiable consiste à conserver son artefact original et un environnement compatible.

Pour réentraîner un modèle identique, il faut également conserver les données, les graines, le code et tous les paramètres. Une identité parfaite n'est toutefois pas garantie si les conditions d'exécution changent.

### Conclusion

Ce TP permet de comparer deux approches AutoML, H2O et FLAML, depuis l'entraînement jusqu'au déploiement derrière un service d'inférence.

H2O propose une plateforme AutoML complète avec différents algorithmes et modèles d'ensemble.

FLAML propose une approche plus légère, particulièrement intéressante pour les applications nécessitant une faible latence.

MLflow assure le suivi des expérimentations, l'enregistrement des modèles et leur mise à disposition.

Le choix d'un modèle de production doit tenir compte à la fois des performances prédictives, des ressources, de l'architecture technique, de la reproductibilité et des exigences métier.

---

## TP07 — Automatiser les workflows MLOps

### Questions du compte rendu

#### Question 1

**Quelle différence de rôle entre un orchestrateur (Prefect), un outil d'automatisation Low-code (Node-RED) et une chaîne d'intégration continue ?**

Ces trois approches permettent d'automatiser certaines opérations, mais elles répondent à des besoins différents.

| Outil | Rôle principal | Exemple d'utilisation |
| --- | --- | --- |
| Prefect | Orchestration des workflows | Planifier et surveiller un pipeline de réentraînement |
| Node-RED | Automatisation graphique et événementielle | Surveiller une API et déclencher une alerte |
| Intégration continue (CI) | Vérification automatique du code | Exécuter des tests après un commit Git |

Prefect permet d'organiser un workflow composé de plusieurs tâches dépendantes.

Il gère notamment :

- L'ordre d'exécution des tâches.
- La planification.
- Les réessais automatiques.
- Les états des exécutions.
- Les journaux et les erreurs.

Node-RED permet de créer des flux d'automatisation à partir de noeuds graphiques.

Il est particulièrement adapté à la surveillance, aux communications HTTP, aux notifications et aux déclenchements par événements.

Une chaîne d'intégration continue, par exemple GitHub Actions, permet de vérifier automatiquement les modifications apportées au code source.

Elle peut exécuter les tests, analyser la qualité du code et vérifier la construction d'une image Docker.

Ces trois approches sont complémentaires : Prefect orchestre le pipeline, Node-RED réagit aux événements et la CI vérifie la qualité du code.

#### Question 2

**Le workflow échoue à 6 h du matin un lundi. Comment l'équipe l'apprend-elle, et que doit-elle trouver ? Comment Node-RED pourrait-il aider ?**

Lorsqu'un workflow Prefect échoue, son exécution apparaît dans un état d'échec dans l'interface de supervision.

Cependant, l'équipe ne peut pas être informée immédiatement si aucune notification automatique n'a été configurée.

Il est donc nécessaire de mettre en place un système d'alertes capable de prévenir les responsables en cas d'échec.

L'équipe doit pouvoir retrouver :

- La date et l'heure de l'échec.
- Le nom du workflow.
- L'identifiant de l'exécution.
- La tâche responsable de l'erreur.
- Le message d'erreur.
- Les journaux d'exécution.
- Le nombre de tentatives effectuées.
- La configuration et les versions utilisées.

Ces informations permettent d'identifier rapidement l'origine du problème et de déterminer les actions nécessaires.

Node-RED peut surveiller périodiquement l'état des services ou interroger l'API de Prefect.

Lorsqu'un état d'échec est détecté, il peut déclencher une notification par e-mail, Microsoft Teams, Slack ou un autre canal configuré.

Il peut également enregistrer l'incident dans un fichier de journalisation, par exemple `reports/alertes.log`.

Cette surveillance réduit le temps nécessaire pour détecter et résoudre les incidents.

Un système d'alertes doit également éviter les notifications répétitives et signaler le retour à un état normal.

#### Question 3

**Pourquoi avoir mis deux réessais sur la tâche de pipeline, mais aucun sur la tâche de validation ?**

La tâche d'exécution du pipeline peut échouer à cause d'un problème temporaire, par exemple :

- Une indisponibilité momentanée de MLflow.
- Une erreur de connexion.
- Une ressource temporairement inaccessible.
- Une surcharge du système.

Deux réessais permettent de relancer automatiquement cette tâche sans intervention humaine.

Avec deux réessais, la tâche peut être exécutée jusqu'à trois fois en comptant la tentative initiale.

En revanche, la tâche de validation vérifie si les résultats du modèle respectent les exigences définies, notamment le seuil minimal de F1-score.

Si le modèle obtient un score inférieur au seuil, il s'agit d'un échec de validation et non nécessairement d'une panne temporaire.

Relancer la même validation sur les mêmes résultats ne modifierait pas la performance du modèle.

Il faut donc identifier la cause de cette insuffisance, modifier éventuellement les données ou la configuration, puis effectuer un nouvel entraînement contrôlé.

| Tâche | Réessais | Justification |
| --- | ---: | --- |
| Exécution du pipeline | 2 | Tolérer certaines erreurs temporaires |
| Validation du modèle | 0 | Ne pas répéter une décision de validation déterministe |

Cette distinction permet d'éviter les réexécutions inutiles et de garantir la fiabilité du processus de validation.

#### Question 4

**Le bouton du flux 1 permet à n'importe qui de relancer le réentraînement. Quels risques voyez-vous, et quelles protections ajouteriez-vous ?**

Un bouton de réentraînement accessible sans authentification peut présenter plusieurs risques.

Parmi ces risques :

- Des réentraînements non autorisés.
- Une consommation excessive des ressources informatiques.
- Le lancement simultané de plusieurs workflows.
- Une augmentation des coûts de calcul.
- La perturbation des autres services.
- L'utilisation de données ou de paramètres non validés.
- L'enregistrement de modèles inutiles.
- Une éventuelle mise en production non autorisée.

Pour sécuriser ce mécanisme, il est nécessaire d'ajouter plusieurs protections.

| Protection | Objectif |
| --- | --- |
| Authentification | Identifier la personne qui déclenche le workflow |
| Autorisation par rôle | Réserver le réentraînement aux utilisateurs autorisés |
| Limitation de fréquence | Éviter les déclenchements excessifs |
| Contrôle de concurrence | Empêcher plusieurs entraînements incompatibles simultanés |
| Validation des paramètres | Refuser les configurations invalides |
| Journalisation | Identifier qui a déclenché une action et quand |
| Validation du modèle | Vérifier les performances avant la promotion |
| Approbation de production | Empêcher un déploiement automatique non autorisé |

Il est également recommandé de séparer les droits permettant de lancer un entraînement de ceux permettant de promouvoir un modèle en production.

Le bouton de réentraînement doit déclencher une procédure contrôlée et non donner un accès illimité au pipeline.

#### Question 5

**Expliquez l'incident de la règle otherwise (étape 8). Quelle leçon en tirer pour toute surveillance automatique ?**

Dans le flux Node-RED, un noeud Switch permet de distinguer les résultats du modèle.

La première règle identifie les transactions frauduleuses, représentées par la valeur 1.

Initialement, la seconde règle utilisait `otherwise`, ce qui signifie que toutes les autres valeurs étaient considérées comme des transactions normales.

Lorsque le service de prédiction est devenu indisponible, le noeud HTTP a transmis un message contenant le texte de l'erreur.

Ce message ne correspondait pas à la valeur 1.

Il a donc été envoyé vers la branche `otherwise` et affiché à tort comme une transaction normale.

Cette situation est dangereuse, car une panne technique ne doit jamais être interprétée comme une absence de fraude.

La correction consiste à utiliser des conditions explicites :

| Condition | Traitement |
| --- | --- |
| Prédiction égale à 1 | Transaction frauduleuse |
| Prédiction égale à 0 | Transaction normale |
| Autre valeur ou erreur HTTP | Erreur technique à traiter |

Un noeud Catch et des contrôles du code HTTP et du contenu de la réponse permettent de traiter les erreurs séparément.

La leçon principale est qu'une surveillance automatique doit distinguer trois situations :

1. Un résultat normal.
2. Un résultat métier anormal.
3. Une défaillance technique.

Il faut toujours tester les scénarios d'échec, et pas uniquement les cas où le service fonctionne correctement.

Une erreur technique ne doit jamais être transformée implicitement en résultat métier positif ou normal.

#### Question 6

**Quels avantages et quels risques voyez-vous à configurer un flux dans une interface graphique plutôt que dans un fichier versionné ? L'export JSON règle-t-il tous les problèmes ?**

L'utilisation d'une interface graphique comme Node-RED permet de construire rapidement des workflows grâce au glisser-déposer et à la connexion de noeuds.

Les principaux avantages sont :

- La simplicité d'utilisation.
- La rapidité de prototypage.
- La visualisation des connexions entre les tâches.
- L'accessibilité pour les utilisateurs non programmeurs.
- La facilité de démonstration.
- L'intégration de nombreux services.

Cependant, une configuration graphique présente certains risques :

- Les modifications peuvent être réalisées sans historique Git.
- Les changements peuvent être difficiles à identifier.
- Plusieurs utilisateurs peuvent modifier le même flux.
- Des paramètres peuvent dépendre de l'environnement local.
- Une mauvaise configuration peut affecter immédiatement un service.
- Les tests automatisés peuvent être plus difficiles à organiser.

Node-RED permet d'exporter les workflows sous forme de fichiers JSON.

Dans notre projet, le fichier `nodered/flows.json` peut être enregistré dans Git.

Cela permet de :

- Conserver l'historique des modifications.
- Comparer plusieurs versions du flux.
- Restaurer une configuration précédente.
- Partager le workflow.
- Faciliter sa réinstallation.

Cependant, l'export JSON ne règle pas tous les problèmes.

Il est également nécessaire de conserver :

- Les versions de Node-RED.
- Les extensions et les noeuds installés.
- Les paramètres de configuration.
- Les variables d'environnement.
- Les tests.
- Les procédures de déploiement.

Les secrets et les identifiants doivent être gérés séparément et ne doivent pas être publiés dans Git.

Des règles de revue, de versionnement et de déploiement restent indispensables pour industrialiser un workflow Low-code.

#### Question 7

**Quel événement, autre qu'une date ou un clic, pourrait déclencher le réentraînement ? Comment le détecteriez-vous ?**

Un événement pertinent pouvant déclencher le réentraînement est la dégradation des performances du modèle en production.

Cette dégradation peut être liée à plusieurs phénomènes :

- Une modification de la distribution des données (Data Drift).
- Une évolution des relations entre les variables et la cible (Concept Drift).
- Une augmentation du nombre de fraudes non détectées.
- Une baisse du F1-score ou du rappel.
- L'arrivée de nouvelles données étiquetées.

Pour détecter un Data Drift, il est possible de comparer régulièrement la distribution des données reçues en production avec celle des données de référence utilisées lors de l'entraînement.

Des indicateurs statistiques comme le Population Stability Index (PSI) ou des tests de comparaison de distributions peuvent être utilisés.

Lorsque les véritables étiquettes deviennent disponibles, il est également possible de recalculer les métriques du modèle.

Le workflow automatisé pourrait suivre les étapes suivantes :

    Collecter les données de production
                    |
    Calculer les indicateurs de surveillance
                    |
    Détecter une dérive ou une baisse de performance
                    |
             Déclencher une alerte
                    |
    Vérifier la disponibilité des données étiquetées
                    |
        Lancer le workflow Prefect
                    |
        Entraîner un nouveau modèle
                    |
          Valider les performances
                    |
       Enregistrer le modèle dans MLflow
                    |
        Approbation avant déploiement

Node-RED pourrait détecter l'événement ou recevoir une notification provenant du système de surveillance.

Prefect pourrait ensuite orchestrer le réentraînement.

Toutefois, une dérive des données ne signifie pas automatiquement que le modèle est devenu mauvais. Il faut analyser la situation et vérifier la qualité des nouvelles données avant de lancer un entraînement.

Le nouveau modèle ne doit être promu en production que s'il respecte les critères de validation définis.

### Conclusion

Ce TP montre l'importance de l'automatisation et de l'orchestration dans une démarche MLOps.

Prefect permet de planifier, exécuter et superviser les pipelines de Machine Learning.

Node-RED facilite les automatisations événementielles, la surveillance des services et le déclenchement d'alertes.

Git assure le versionnement des workflows, tandis que MLflow conserve la traçabilité des expérimentations et des modèles.

L'intégration de ces outils permet de construire une chaîne MLOps plus fiable, reproductible, sécurisée et capable de réagir aux incidents.

---

## TP08 — Appliquer des techniques XAI

### Questions du compte rendu

#### Question 1

**Rédigez la phrase destinée à Mme Benali, puis le contrefactuel que vous lui proposeriez. Pourquoi pas « ayez 92 mois d'ancienneté » ?**

Dans le cas fictif de Mme Benali, les caractéristiques de la transaction sont :

| Variable | Valeur |
| --- | --- |
| Montant | 1800 MAD |
| Ancienneté | 30 mois |
| Transactions sur 24 heures | 4 |
| Nuit | 1 |

Le modèle Random Forest attribue à cette transaction un score de fraude de référence de 0.8899.

L'explication locale SHAP permet de décomposer cette prédiction :

| Élément | Contribution |
| --- | ---: |
| Valeur de base | 0.1153 |
| Nuit | +0.3677 |
| Montant | +0.3555 |
| Ancienneté | +0.0798 |
| Fréquence sur 24 heures | -0.0284 |
| Score final | 0.8899 |

La phrase destinée à Mme Benali pourrait être :

« Votre transaction a été signalée pour vérification, principalement en raison de son montant élevé et de son caractère nocturne. Ce signalement ne signifie pas que vous avez commis une fraude. »

Un contrefactuel est une modification hypothétique des caractéristiques d'une observation qui pourrait changer la décision du modèle.

Les résultats de référence sont :

| Situation hypothétique | Score de fraude |
| --- | ---: |
| Situation initiale | 0.890 |
| Même transaction pendant la journée | 0.098 |
| Montant ramené à 530 MAD | 0.415 |
| Ancienneté portée à 92 mois | 0.397 |

Le contrefactuel le plus actionnable dans cet exercice serait d'effectuer le même paiement pendant la journée, si cela est possible.

Il faut toutefois préciser que ce résultat représente une simulation du modèle et non une garantie d'autorisation bancaire.

Demander à Mme Benali d'avoir 92 mois d'ancienneté est peu pertinent, car elle ne peut pas modifier immédiatement cette caractéristique.

Une explication destinée à un client doit être compréhensible, fidèle au modèle, réaliste et actionnable.

#### Question 2

**MDI, permutation et SHAP global donnent-ils le même classement ? Expliquez la différence sur nuit entre MDI (0,093) et permutation (0,193).**

Ces trois méthodes permettent d'évaluer l'importance des variables, mais elles ne mesurent pas exactement le même phénomène.

Les résultats de référence de l'énoncé sont :

| Variable | MDI | Permutation | SHAP global |
| --- | ---: | ---: | ---: |
| montant | 0.480 | 0.591 | 0.1155 |
| anciennete | 0.236 | 0.263 | 0.0578 |
| freq_24h | 0.191 | 0.265 | 0.0555 |
| nuit | 0.093 | 0.193 | 0.0572 |

Les classements sont :

- MDI : montant, anciennete, freq_24h, nuit.
- Permutation : montant, freq_24h, anciennete, nuit.
- SHAP global : montant, anciennete, nuit, freq_24h.

Toutes les méthodes identifient le montant comme la variable la plus importante, mais le classement des autres variables diffère.

MDI mesure la diminution moyenne de l'impureté produite par les divisions des arbres utilisant une variable.

La permutation mesure la diminution de la performance du modèle lorsqu'une variable est mélangée aléatoirement.

SHAP global mesure ici la moyenne des valeurs absolues des contributions SHAP individuelles.

La variable `nuit` possède seulement deux valeurs possibles, contrairement au montant qui possède de nombreuses valeurs distinctes.

MDI peut favoriser les variables continues proposant davantage de points de séparation.

La permutation révèle que la suppression de l'information liée à `nuit` entraîne une diminution notable du F1-score.

Les valeurs 0.093 et 0.193 ne sont toutefois pas directement comparables, car elles correspondent à des unités et à des méthodes différentes.

Il est donc préférable de combiner plusieurs méthodes d'explicabilité plutôt que de se fier à un seul classement.

#### Question 3

**LIME : quelles contributions sont stables, lesquelles changent de signe ? Quelle règle adopter avant de communiquer une explication à un client ?**

LIME construit un modèle interprétable local en générant des observations artificielles autour de la transaction étudiée.

Comme cette génération contient une composante aléatoire, les contributions peuvent varier selon la graine et le nombre de voisins utilisés.

Les résultats de référence du TP montrent :

| Variable | Stabilité observée |
| --- | --- |
| montant | Contribution positive stable |
| nuit | Contribution positive stable |
| anciennete | Peut changer de signe avec 500 voisins |
| freq_24h | Peut changer de signe avec 2000 voisins |

Par exemple, pour l'ancienneté avec 500 voisins, les contributions peuvent passer de -0.007 à +0.060.

Pour la fréquence avec 2000 voisins, elles peuvent passer de -0.037 à +0.012.

Cela signifie que certaines explications locales dépendent de la configuration de LIME et ne doivent pas être présentées comme des certitudes.

Avant de communiquer une explication à un client, il faut :

- Répéter LIME avec plusieurs graines.
- Comparer différentes tailles de voisinage.
- Vérifier la stabilité des signes et des contributions.
- Contrôler la fidélité de l'explication au modèle.
- Comparer les résultats avec une autre méthode, par exemple SHAP.
- Communiquer uniquement les facteurs suffisamment robustes.

Dans le cas de Mme Benali, le montant et le caractère nocturne constituent les facteurs les plus stables dans les résultats de référence.

#### Question 4

**À l'étape 7, quelle information a révélé la fuite, et pourquoi un F1 de 0,93 aurait-il dû alerter ?**

La fuite de données est révélée par l'importance anormalement élevée de la variable `statut_enquete`.

Les résultats de référence sont :

| Modèle | F1-score |
| --- | ---: |
| Modèle initial | 0.8636 |
| Modèle avec fuite | 0.9323 |

La variable `statut_enquete` obtient une importance par permutation de 0.754.

Cette variable représente une information obtenue après l'enquête bancaire et n'est donc pas disponible au moment où la transaction doit être évaluée.

Elle est fortement liée à la variable cible `fraude`.

Le modèle utilise ainsi une information provenant indirectement du résultat qu'il doit prédire.

Ce phénomène est appelé une fuite de données ou Data Leakage.

Le F1-score élevé aurait dû alerter, car l'amélioration brutale des performances après l'ajout d'une variable nécessite une justification.

Un score élevé n'est pas une preuve suffisante de fuite, mais constitue un signal à examiner lorsque sa progression est inattendue.

Pour éviter cette situation, il faut :

- Vérifier la provenance de chaque variable.
- Vérifier sa disponibilité au moment de la prédiction.
- Exclure les informations postérieures à la décision.
- Examiner les importances des variables.
- Contrôler les performances obtenues.
- Utiliser un protocole d'évaluation adapté.

#### Question 5

**La logistique avec log(montant) atteint 0,8593 contre 0,8636 pour la forêt. Quel modèle mettriez-vous en production pour bloquer des paiements, et pourquoi ?**

Les deux modèles possèdent des performances de référence très proches.

| Modèle | F1-score |
| --- | ---: |
| Random Forest | 0.8636 |
| Régression logistique avec log(montant) | 0.8593 |

L'écart est :

    0.8636 - 0.8593 = 0.0043

Cela représente seulement 0.43 point de pourcentage.

La régression logistique possède plusieurs avantages :

- Une structure plus simple.
- Des coefficients interprétables.
- Une facilité de maintenance.
- Une faible complexité de prédiction.
- Une meilleure transparence lors des audits.

La transformation logarithmique du montant permet de mieux représenter sa distribution et sa relation avec le risque de fraude.

Pour un système bancaire sensible, je privilégierais la régression logistique si elle respecte les exigences de rappel, de précision, de calibration et d'équité.

Le faible écart de F1-score ne justifie pas nécessairement l'utilisation d'un modèle plus complexe.

Cependant, une décision définitive exige une comparaison des coûts des erreurs et des autres critères de performance sur les mêmes données.

Le modèle devrait servir à signaler les transactions nécessitant une vérification, plutôt qu'à justifier automatiquement un blocage définitif sans contrôle approprié.

#### Question 6

**Le modèle ne voit pas le groupe. Pourquoi les clients honnêtes du groupe B ont-ils deux fois plus de fausses alertes ? Quelle métrique d'équité choisiriez-vous, et pourquoi ?**

Dans ce TP, les groupes A et B sont des groupes fictifs créés pour étudier l'équité algorithmique.

Même si la variable `groupe` n'est pas utilisée pendant l'entraînement, certaines caractéristiques peuvent être corrélées avec l'appartenance à un groupe.

Dans notre exemple, l'ancienneté constitue une variable proxy.

Le groupe B contient une proportion plus importante de clients récents.

Comme le modèle utilise l'ancienneté pour estimer le risque de fraude, les prédictions peuvent affecter différemment les deux groupes.

Les résultats de référence sont :

| Groupe | Taux de fausses alertes | Rappel |
| --- | ---: | ---: |
| A | 1.08 % | 84.62 % |
| B | 2.13 % | 85.51 % |

Le rapport des taux de fausses alertes est :

    2.13 / 1.08 = 1.97

Les clients honnêtes du groupe B subissent donc environ deux fois plus de fausses alertes.

Je choisirais principalement le False Positive Rate (FPR), correspondant à :

    FPR = FP / (FP + TN)

Cette métrique mesure la proportion de transactions légitimes incorrectement signalées.

Elle est particulièrement pertinente lorsque les fausses alertes peuvent pénaliser les clients honnêtes.

On peut également examiner l'Equalized Odds, qui compare les taux de faux positifs et les taux de vrais positifs entre les groupes.

L'objectif est d'analyser les différences de traitement tout en maintenant des performances satisfaisantes de détection.

L'absence d'une variable sensible dans les données d'entraînement ne garantit donc pas automatiquement l'équité d'un modèle.

#### Question 7

**Orange partage la contribution de nuit entre deux colonnes et H2O donne des log-cotes : comment comparer honnêtement des explications venant d'outils différents ?**

Les outils d'explicabilité ne représentent pas toujours les contributions dans le même format.

Dans Orange, la variable catégorielle `nuit` peut être transformée en deux colonnes :

- nuit=0.
- nuit=1.

Pour retrouver la contribution de la variable d'origine, il faut regrouper ses contributions encodées.

Les contributions de référence sont approximativement +0.18 et +0.17, soit un total proche de +0.35 à +0.36 selon l'arrondi.

Dans H2O XGBoost, les contributions sont exprimées sous forme de log-cotes.

Les valeurs de référence sont :

| Élément | Contribution en log-cotes |
| --- | ---: |
| Valeur de base | -2.463 |
| montant | +3.023 |
| anciennete | +0.456 |
| freq_24h | -0.723 |
| nuit | +3.384 |

La somme des contributions est :

    -2.463 + 3.023 + 0.456 - 0.723 + 3.384 = 3.677

La fonction sigmoïde permet de transformer cette somme en probabilité :

    P = 1 / (1 + exp(-3.677))

On obtient une probabilité d'environ 0.975.

Pour comparer honnêtement différentes explications, il faut :

- Sélectionner la même observation.
- Identifier la même classe cible.
- Vérifier les unités de contribution.
- Regrouper les variables issues d'un encodage.
- Tenir compte des valeurs de base.
- Distinguer les explications additives et les approximations locales.
- Examiner les directions et les classements des contributions.
- Tenir compte des différences entre les modèles.

Il ne faut pas comparer directement une contribution de +0.36 exprimée en probabilité à une contribution de +3.384 exprimée en log-cotes.

La transformation sigmoïde s'applique à la somme des log-cotes, et non indépendamment à chaque contribution pour obtenir des contributions additives en probabilité.

#### Question 8

**Le garde-fou 1 de l'étape 14 repère statut_enquete par son nom. Si la colonne fautive s'appelait montant_verifie, quel garde-fou la détecterait encore ? Calculez la part de la variable en tête.**

Le deuxième garde-fou vérifie si une seule variable concentre une proportion excessive de l'importance totale.

Il utilise la formule suivante :

    Part = importance maximale / somme des importances positives

Les importances de référence du modèle avec fuite sont :

| Variable | Importance |
| --- | ---: |
| statut_enquete | 0.754 |
| montant | 0.285 |
| nuit | 0.056 |
| anciennete | 0.046 |
| freq_24h | 0.045 |

La somme des importances positives est :

    0.754 + 0.285 + 0.056 + 0.046 + 0.045 = 1.186

La part de la variable dominante est :

    0.754 / 1.186 = 0.63575

Cela représente environ 63.6 % de l'importance totale.

Le seuil maximal autorisé par le deuxième garde-fou est fixé à 60 %.

Comme 63.6 % est supérieur à 60 %, le contrôle détecterait cette concentration anormale même si le nom de la variable était modifié.

Il faut également préciser que le premier garde-fou utilise une liste de variables autorisées :

    montant
    anciennete
    freq_24h
    nuit

Dans le code réel du TP, une variable appelée `montant_verifie` serait donc également rejetée par le premier garde-fou, puisqu'elle ne figure pas dans cette liste.

Si elle était naïvement ajoutée à la liste, le deuxième garde-fou resterait capable de signaler son importance excessive.

Ces deux contrôles sont complémentaires et ne suffisent pas à garantir l'absence de toute fuite de données.

#### Question 9

**Quels éléments de ce TP permettraient de reconstituer la décision de Mme Benali dans six mois ?**

Pour reconstituer et expliquer une décision ancienne, il faut conserver les informations relatives à la transaction, au modèle et à son environnement d'exécution.

| Élément | Utilité |
| --- | --- |
| Données d'entrée | Retrouver les caractéristiques de la transaction |
| Version du modèle | Identifier le modèle réellement utilisé |
| Run ID MLflow | Retrouver l'expérimentation correspondante |
| Commit Git | Retrouver la version du code |
| Empreinte DVC | Retrouver la version des données |
| Hyperparamètres | Connaître la configuration du modèle |
| Dépendances Python | Recréer un environnement compatible |
| Score de fraude | Retrouver le résultat de la prédiction |
| Seuil de décision | Expliquer la classification obtenue |
| Contributions SHAP | Identifier les facteurs ayant influencé la décision |
| Explications LIME | Fournir une explication locale complémentaire |
| Fiche modèle | Connaître les performances, limites et usages prévus |
| Journaux Prefect | Retrouver les résultats des contrôles d'explicabilité |

Les artefacts graphiques produits dans ce TP comprennent notamment :

- reports/shap_global.png
- reports/shap_benali.png
- reports/shap_montant.png
- reports/pdp_ice.png
- reports/monotonie.png
- reports/h2o_shap.png

La fiche `MODEL_CARD.md` permet de documenter le modèle, ses performances, ses usages prévus et ses limites.

Pour reproduire précisément une explication, il faut également conserver les paramètres et les versions des outils XAI, les données de référence utilisées et les graines aléatoires.

Les données relatives aux décisions individuelles doivent être conservées dans un système sécurisé avec des règles de confidentialité appropriées.

MLflow permet de journaliser les artefacts du modèle, mais le service d'inférence doit également enregistrer les informations nécessaires à la traçabilité des décisions individuelles.

### Résultat local à rapprocher des artefacts

Le suivi des travaux indique un F1-score EBM de 0,8538. Ce résultat local rapporté doit être rapproché du journal d’entraînement ; les scores de fraude du tableau suivant sont des références distinctes.

### Tableau de synthèse — Même dossier, cinq outils

Les valeurs ci-dessous correspondent aux résultats de référence de l'énoncé.

| Outil | Score de fraude | Deux facteurs principaux | Forme de l'explication | Nature | Code |
| --- | ---: | --- | --- | --- | --- |
| Random Forest + SHAP | 0.890 | Nuit, montant | Contributions en probabilité | Additive exacte pour la sortie expliquée | Python |
| Random Forest + LIME | 0.890 | Montant, nuit | Règles locales | Approximative | Python |
| EBM / InterpretML | 0.984 | Montant, nuit | Log-cotes | Additive exacte | Python |
| Orange Explain | 0.910 | Montant, nuit | Contributions en probabilité | Dépend de l'explainer utilisé | Low-code |
| H2O XGBoost | 0.975 | Nuit, montant | Log-cotes | Additive exacte pour la sortie brute | Python et H2O |

Malgré les différences entre les modèles, les outils identifient principalement le montant et le caractère nocturne comme facteurs importants.

Cette convergence renforce l'intérêt d'une analyse comparative, sans rendre les valeurs numériques directement interchangeables.

### Conclusion

Ce TP montre que la performance d'un modèle de Machine Learning ne suffit pas à garantir sa fiabilité.

Les techniques XAI permettent de comprendre les prédictions, de détecter certaines fuites de données, d'analyser l'équité et de faciliter la communication des décisions.

SHAP, LIME, Orange, H2O et InterpretML proposent des méthodes complémentaires.

L'intégration de ces techniques avec MLflow et Prefect permet de conserver les explications et d'automatiser certains contrôles avant la mise en production.

Les résultats numériques présentés comme références proviennent de l'énoncé du professeur et ne doivent pas être confondus avec de nouvelles mesures réalisées localement.

---

## TP 9 - Conteneurisation Docker et deploiement Kubernetes

### 1. Presentation

Ce TP porte sur la conteneurisation et le deploiement d'un modele de Machine Learning pour la detection de fraude bancaire.

Le projet reutilise le modele entraine lors des TP MLOps precedents.

L'objectif est de deployer une API FastAPI avec Docker, puis de gerer son execution et sa disponibilite avec Kubernetes.

### 2. Objectifs

- Comprendre les images et les conteneurs Docker.
- Conteneuriser une API de prediction avec FastAPI.
- Optimiser la construction des images avec le cache Docker.
- Exporter et importer une image Docker.
- Creer un cluster Kubernetes local avec kind.
- Deployer une application avec Deployment et Service.
- Tester la repartition des requetes entre plusieurs pods.
- Demonstrer le scaling et l'auto-reparation.
- Realiser un Rolling Update sans interruption.
- Simuler une panne et effectuer un rollback.

### 3. Technologies utilisees

| Technologie | Role |
|---|---|
| Python 3.12 | Environnement du conteneur |
| FastAPI | API REST de prediction |
| scikit-learn 1.9.1 | Modele de Machine Learning |
| Docker Desktop | Conteneurisation |
| Kubernetes | Orchestration |
| kind 0.33.0 | Cluster Kubernetes local |
| kubectl 1.36.1 | Administration Kubernetes |
| VS Code | Developpement |
| Git | Versionnement |

### 4. Structure du projet

```text
fraude-api/
|
|-- api/
|   |-- main.py
|   |-- client.py
|
|-- models/
|   |-- model.pkl
|
|-- k8s/
|   |-- deployment.yaml
|   |-- service.yaml
|
|-- requirements.txt
|-- Dockerfile
|-- .dockerignore
|-- README.md
```

### 5. Architecture

Le modele de detection de fraude est expose par une API FastAPI.

Architecture de deploiement :

```text
Client HTTP
    |
    v
Kubernetes Service
    |
    v
Kubernetes Deployment
    |
    +---- Pod 1 : FastAPI + modele ML
    |
    +---- Pod 2 : FastAPI + modele ML
```

Le Service Kubernetes fournit une adresse unique et repartit les requetes entre les pods disponibles.

### 6. API de prediction

#### GET /health

Verifie la disponibilite du service.

#### POST /predict

Recoit une transaction contenant quatre variables :

- montant
- anciennete
- freq_24h
- nuit

Exemple de transaction :

```json
{
  "montant": 1800,
  "anciennete": 30,
  "freq_24h": 4,
  "nuit": 1
}
```

Resultat reel avec le modele utilise :

```json
{
  "fraude": true,
  "probabilite": 0.6738,
  "version": "1.0"
}
```

La reponse complete comprend aussi le champ `hote`.

Remarque : l'enonce attend 0.8899. Le modele disponible dans ce projet produit 0.6738. Cette valeur est rapportee comme confirmee en local, dans Docker et dans Kubernetes. Elle differe de celle des TP10 et TP11 (0.8899) ; comparer les empreintes et versions des fichiers model.pkl avant de conclure que le modele est identique.

### 7. Partie A - Docker

#### Construction de l'image

```powershell
docker build -t fraude-api:1.0 .
```

#### Execution du conteneur

```powershell
docker run -d --name fraude -p 8000:8000 fraude-api:1.0
```

#### Verification

```powershell
docker ps
Invoke-RestMethod http://localhost:8000/health
```

Documentation interactive :

http://localhost:8000/docs

#### Observation et nettoyage

```powershell
docker logs fraude
docker stats --no-stream fraude
docker stop fraude
docker rm fraude
```

### 8. Optimisation du cache Docker

Deux organisations du Dockerfile ont ete comparees.

| Construction | Duree mesuree |
|---|---:|
| Construction initiale | 84.4 s |
| Reconstruction optimisee | 1.6 s |
| Reconstruction non optimisee | 102.9 s |

Le Dockerfile optimise installe les dependances avant de copier le code de l'application.

Les couches contenant les bibliotheques peuvent ainsi etre reutilisees lorsque seul le code change.

La reconstruction non optimisee est environ 64.3 fois plus lente.

### 9. Portabilite Docker

L'image a ete exportee dans un fichier TAR puis rechargee.

```powershell
docker save -o fraude-api-1.0.tar fraude-api:1.0
docker load -i fraude-api-1.0.tar
```

Resultats :

- Taille de l'archive : 150.90 Mio
- Image avant export : 330ad290a183
- Image apres import : 330ad290a183

L'identifiant est reste identique, ce qui confirme la portabilite de l'image.

### 10. Partie B - Kubernetes

#### Creation du cluster

```powershell
kind create cluster --name tp-mlops
kubectl get nodes
```

#### Chargement de l'image

```powershell
kind load docker-image fraude-api:1.0 --name tp-mlops
```

#### Deploiement

```powershell
kubectl apply -f k8s/
kubectl get deployments,services,pods
```

Le Deployment maintient initialement deux pods.

Le Service expose l'application dans le cluster sur le port 80.

#### Acces depuis Windows

```powershell
kubectl port-forward service/fraude-api 8080:80
```

L'API est alors accessible sur :

http://localhost:8080/docs

### 11. Repartition des requetes

#### Test avec 2 pods

Commande :

```powershell
kubectl run client --rm -i --restart=Never --image=fraude-api:1.0 -- python api/client.py 10
```

Resultats :

- Pod 1 : 59 requetes
- Pod 2 : 55 requetes
- Total : 114 requetes
- Erreurs : 0

Le Service Kubernetes repartit les requetes entre les deux pods.

### 12. Scaling horizontal

Commande :

```powershell
kubectl scale deployment fraude-api --replicas=4
```

Resultats :

| Pod | Requetes |
|---|---:|
| s224d | 18 |
| rs5t4 | 23 |
| 25jlw | 17 |
| tj8gh | 16 |
| Total | 74 |

Les quatre pods sont devenus operationnels.

Aucune erreur n'a ete detectee pendant le test.

### 13. Auto-reparation

Un pod a ete supprime volontairement.

Pod supprime :

fraude-api-7b597b698c-rs5t4

Nouveau pod cree automatiquement :

fraude-api-7b597b698c-cn2kb

Le nouveau pod est devenu `1/1 Running`.

Kubernetes a restaure automatiquement les quatre replicas attendus.

Le Deployment a ensuite ete ramene a deux replicas.

### 14. Rolling Update

Une version 2.0 a ete construite et deployee progressivement.

Commandes :

```powershell
docker build -t fraude-api:2.0 .
kind load docker-image fraude-api:2.0 --name tp-mlops
kubectl set image deployment/fraude-api api=fraude-api:2.0
kubectl rollout status deployment/fraude-api
```

Resultats mesures :

- Requetes traitees : 391
- Erreurs : 0
- Coexistence temporaire des versions 1.0 et 2.0
- Remplacement progressif des anciens pods

La mise a jour s'est effectuee sans interruption observee du service.

### 15. Simulation de panne et rollback

Une version 2.1 volontairement defectueuse a ete creee.

Erreur introduite :

```python
modele = joblib.load("models/modele.pkl")
```

Le fichier `modele.pkl` n'existant pas, le nouveau conteneur echoue au demarrage.

Erreur observee :

```text
FileNotFoundError:
No such file or directory: 'models/modele.pkl'
```

Resultats :

- Pod defectueux : 0/1 Error
- Trois redemarrages observes
- Mise a jour non terminee
- Deux pods de version 2.0 toujours disponibles

Retour arriere :

```powershell
kubectl rollout undo deployment/fraude-api
kubectl rollout status deployment/fraude-api
```

Le rollback a restaure la version 2.0 avec deux pods fonctionnels.

### 16. Nettoyage

Commandes executees :

```powershell
kubectl delete -f k8s/
kind delete cluster --name tp-mlops
docker rmi fraude-api:2.0 fraude-api:2.1
Remove-Item fraude-api-1.0.tar
```

L'image `fraude-api:1.0` et les fichiers du projet ont ete conserves.

### 17. Conclusion

Ce TP a permis de mettre en pratique les principales techniques de conteneurisation et d'orchestration des applications intelligentes.

Docker a permis de construire un environnement reproductible et portable.

Kubernetes a permis de demontrer :

- La haute disponibilite avec plusieurs replicas.
- La repartition des requetes.
- Le scaling horizontal.
- L'auto-reparation des pods.
- La mise a jour progressive sans erreur observee.
- Le rollback apres une version defectueuse.

La prediction obtenue est identique dans les trois environnements testes : 0.6738.

Cette valeur differe de la reference 0.8899 de l'enonce, ce qui indique qu'une verification du modele de reference reste necessaire.

Le projet constitue une mise en pratique des principes MLOps de deploiement, de reproductibilite et de disponibilite des services de Machine Learning.

### 18. Questions du compte rendu

#### Question 1

**Expliquez la différence entre une image et un conteneur à partir de l'étape 1. Après une modification de api/main.py, que faut-il faire pour que le conteneur utilise le nouveau code ?**

Une image Docker est un ensemble de couches contenant le code source, les bibliothèques, les dépendances et la configuration nécessaires à l'exécution d'une application.

Dans notre projet, l'image `fraude-api:1.0` contient notamment :

- Python 3.12.
- FastAPI.
- Scikit-learn.
- Le code de l'API.
- Le modèle de détection de fraude.

Un conteneur Docker est une instance créée à partir d'une image et pouvant être exécutée.

Plusieurs conteneurs peuvent être créés à partir de la même image.

Lorsque le fichier `api/main.py` est modifié, l'image existante ne contient pas automatiquement le nouveau code.

Il faut reconstruire une image :

    docker build -t fraude-api:1.1 .

Puis arrêter et supprimer l'ancien conteneur :

    docker stop fraude
    docker rm fraude

Enfin, il faut créer un nouveau conteneur à partir de la nouvelle image :

    docker run -d --name fraude -p 8000:8000 fraude-api:1.1

Le nouveau conteneur utilise alors le code mis à jour.

#### Question 2

**Pourquoi requirements.txt utilise-t-il == ? Que risquerait-on avec scikit-learn sans version, sachant que le modèle a été entraîné avec la 1.9.1 ?**

L'opérateur `==` permet de fixer précisément la version d'une bibliothèque Python.

Dans notre projet, le modèle a été entraîné avec scikit-learn 1.9.1.

La configuration des dépendances doit donc conserver une version compatible :

    scikit-learn==1.9.1

Sans version fixée, pip pourrait installer une version plus récente lors d'une nouvelle construction de l'image.

Cela pourrait provoquer :

- Une incompatibilité avec le modèle sérialisé.
- Une erreur lors du chargement du fichier model.pkl.
- Une modification du comportement de certaines fonctions.
- Des prédictions différentes.
- Une impossibilité de reproduire exactement l'environnement initial.

Le versionnement des dépendances améliore donc la reproductibilité du modèle et la stabilité du déploiement.

Pour une reproductibilité plus complète, il faut également conserver les versions des dépendances indirectes et de l'image de base Docker.

#### Question 3

**Donnez vos deux durées de reconstruction de l'étape 9 et expliquez l'écart avec les notions de couche et de cache.**

Les durées réellement mesurées pendant notre TP sont :

| Type de construction | Durée |
| --- | ---: |
| Construction initiale | 84.4 secondes |
| Reconstruction optimisée | 1.6 seconde |
| Reconstruction non optimisée | 102.9 secondes |

Le rapport entre les deux durées de reconstruction est :

    102.9 / 1.6 = 64.3125

La reconstruction non optimisée est donc environ 64.3 fois plus lente.

Docker construit une image en plusieurs couches.

Lorsqu'une instruction et ses dépendances restent inchangées, Docker peut réutiliser la couche correspondante depuis son cache.

Dans le Dockerfile optimisé, le fichier requirements.txt est copié avant le code de l'application :

    COPY requirements.txt .
    RUN pip install --no-cache-dir -r requirements.txt
    COPY api/ ./api/

Lorsque seul le code change, les couches contenant les dépendances restent valides et peuvent être réutilisées.

Dans le Dockerfile non optimisé, la copie du projet intervient avant l'installation des dépendances :

    COPY . .
    RUN pip install --no-cache-dir -r requirements.txt

Chaque modification du code peut invalider la couche de copie ainsi que les couches suivantes.

Les bibliothèques doivent alors être réinstallées.

L'ordre des instructions du Dockerfile a donc un impact important sur le temps de reconstruction.

#### Question 4

**Quelle est la différence entre RUN et CMD ? Pourquoi --host 0.0.0.0 ? EXPOSE 8000 suffit-il à rendre le service joignable depuis votre machine ?**

L'instruction RUN exécute une commande pendant la construction de l'image Docker.

Elle est utilisée notamment pour installer les dépendances :

    RUN pip install --no-cache-dir -r requirements.txt

L'instruction CMD définit la commande exécutée par défaut lors du démarrage d'un conteneur.

Dans notre projet, elle permet de démarrer le serveur Uvicorn :

    CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]

L'adresse 0.0.0.0 permet au serveur d'écouter sur toutes les interfaces réseau IPv4 du conteneur.

Si le serveur écoutait uniquement sur 127.0.0.1, il ne serait accessible que depuis l'environnement local du conteneur.

L'instruction EXPOSE 8000 documente le port utilisé par l'application, mais ne publie pas automatiquement ce port sur la machine hôte.

Pour rendre le service accessible depuis Windows, il faut publier le port :

    docker run -d --name fraude -p 8000:8000 fraude-api:1.0

L'API devient alors accessible sur :

    http://localhost:8000

#### Question 5

**Quel est le rôle du Deployment, du Service et de l'étiquette app: fraude-api ? Que se passerait-il si le selector du Service indiquait app: fraude ?**

Le Deployment Kubernetes est chargé de maintenir l'état désiré de l'application.

Dans notre projet, il maintient initialement deux replicas de l'API de détection de fraude.

Il assure notamment :

- La création des pods.
- Le maintien du nombre de replicas.
- Le remplacement des pods défaillants.
- Les mises à jour progressives.
- Le retour à une version précédente.

Le Service Kubernetes fournit une adresse réseau stable permettant d'accéder à l'application et de répartir les requêtes entre les pods disponibles.

L'étiquette `app: fraude-api` permet d'identifier les pods appartenant à notre application.

Le Service utilise un selector correspondant à cette étiquette :

    selector:
      app: fraude-api

Si le selector indiquait `app: fraude`, il ne correspondrait plus aux étiquettes des pods de notre application.

En l'absence d'autres pods portant cette étiquette, le Service ne disposerait d'aucune destination valide.

Les pods pourraient être opérationnels, mais les clients ne pourraient pas accéder correctement à l'API par l'intermédiaire du Service.

La cohérence entre les labels et les selectors est donc indispensable.

#### Question 6

**Pourquoi les pods passent-ils par 0/1 avant 1/1 ? Sans readinessProbe, que se serait-il passé pour les clients lors du déploiement de la version 2.1 ?**

L'état 0/1 signifie que le conteneur du pod n'est pas encore considéré comme prêt.

Pendant le démarrage, l'application doit notamment :

- Initialiser Python.
- Importer les bibliothèques.
- Charger le modèle de Machine Learning.
- Démarrer Uvicorn.
- Rendre l'API opérationnelle.

La readinessProbe interroge le point de terminaison `/health` afin de vérifier si le service peut recevoir des requêtes.

Une fois cette vérification réussie, le pod passe à l'état 1/1 et peut recevoir du trafic.

Lors du déploiement de la version 2.1, nous avons volontairement introduit une erreur dans le chemin du modèle :

    modele = joblib.load("models/modele.pkl")

Le fichier modele.pkl n'existait pas.

Les résultats réellement observés sont :

- Pod défectueux dans l'état 0/1 Error.
- Trois redémarrages observés.
- Déploiement non terminé.
- Deux pods de version 2.0 toujours disponibles.

La readinessProbe constitue une protection contre l'envoi de requêtes vers un pod qui n'est pas prêt.

Sans cette vérification, Kubernetes pourrait considérer un conteneur comme disponible avant que son application soit réellement opérationnelle.

Cela pourrait provoquer des échecs de requêtes ou une interruption pendant une mise à jour.

Dans notre cas précis, le conteneur de version 2.1 échouait également au démarrage. Kubernetes pouvait donc détecter sa panne indépendamment de la readinessProbe.

Nous avons ensuite effectué un rollback :

    kubectl rollout undo deployment/fraude-api

La version 2.0 a été restaurée avec deux pods fonctionnels.

#### Question 7

**Combien d'erreurs le client a-t-il comptées pendant la mise à jour de l'étape 18 ? À quoi sert la ligne preStop ?**

Pendant le Rolling Update de la version 1.0 vers la version 2.0, nous avons obtenu les résultats suivants :

| Indicateur | Résultat réel |
| --- | ---: |
| Requêtes traitées | 391 |
| Nombre d'erreurs | 0 |
| Taux d'erreur observé | 0 % |

Les deux versions de l'application ont coexisté temporairement pendant le remplacement progressif des pods.

Aucune interruption n'a été observée pendant ce test.

La configuration preStop permet de définir une action à effectuer avant l'arrêt d'un conteneur.

Dans le Deployment de ce TP :

    lifecycle:
      preStop:
        exec:
          command: ["sleep", "5"]

Cette temporisation laisse un délai de cinq secondes avant l'arrêt effectif de l'application.

Elle contribue à laisser le temps au retrait du pod des destinations du Service de se propager et aux requêtes en cours de se terminer.

Cela réduit le risque d'interruption lors du remplacement des pods.

Le hook preStop doit être associé à une stratégie d'arrêt correcte, à un délai de terminaison suffisant et à la readinessProbe.

Il ne garantit pas à lui seul l'absence d'erreurs dans toutes les situations.

#### Question 8

**Remplissez le tableau avantage / mesure obtenue pour la cohérence, la portabilité et l'évolutivité.**

Les résultats réellement obtenus pendant notre TP sont les suivants.

| Avantage | Mesure obtenue |
| --- | --- |
| Cohérence | Score de fraude de 0.6738 dans les trois environnements : local, Docker et Kubernetes. |
| Portabilité | Image exportée dans une archive TAR de 150.90 Mio puis importée avec succès. Identifiant conservé : 330ad290a183. |
| Optimisation | Reconstruction Docker optimisée en 1.6 s contre 102.9 s pour la version non optimisée. |
| Répartition des requêtes | 114 requêtes réparties entre deux pods, avec 59 et 55 requêtes et aucune erreur. |
| Évolutivité | Passage de deux à quatre replicas. Les quatre pods ont traité respectivement 18, 23, 17 et 16 requêtes, soit 74 requêtes sans erreur. |
| Auto-réparation | Après suppression d'un pod, Kubernetes a créé automatiquement un nouveau pod pour restaurer les quatre replicas attendus. |
| Haute disponibilité | Rolling Update avec 391 requêtes traitées et aucune erreur observée. |
| Tolérance aux défaillances | Version 2.1 défectueuse détectée, maintien de deux pods opérationnels de version 2.0. |
| Rollback | Retour réussi vers la version 2.0 avec deux pods fonctionnels. |

Concernant l'auto-réparation, les pods observés sont :

- Pod supprimé : fraude-api-7b597b698c-rs5t4.
- Nouveau pod : fraude-api-7b597b698c-cn2kb.
- État final : 1/1 Running.

Il faut noter que le nombre total de requêtes avec deux et quatre pods provient de tests de durées différentes.

Ces valeurs démontrent que les requêtes ont été réparties entre les replicas, mais elles ne suffisent pas à mesurer une accélération proportionnelle du débit.

Concernant la cohérence des prédictions, l'énoncé du professeur indique une valeur de référence de 0.8899.

Le modèle effectivement disponible dans notre projet a produit une valeur de 0.6738.

Cette valeur a été confirmée dans les trois environnements.

Le test de cohérence est donc réussi pour le modèle utilisé, même si son score diffère de celui de référence. L'identification exacte de l'origine de cette différence nécessiterait une vérification des versions des modèles.

### 19. Conclusion du compte rendu

Les résultats obtenus démontrent les avantages de Docker et de Kubernetes dans une démarche MLOps.

Docker garantit un environnement de déploiement portable et permet d'optimiser la construction des images grâce au cache.

Kubernetes permet de maintenir les replicas attendus, de répartir les requêtes, de remplacer les pods défaillants et d'effectuer des mises à jour progressives.

Notre expérimentation a notamment permis de traiter 391 requêtes sans erreur pendant le Rolling Update et de restaurer une version fonctionnelle après le déploiement d'une version défectueuse.

Ces résultats illustrent l'importance de la conteneurisation, de l'orchestration et de la supervision pour le déploiement fiable des modèles de Machine Learning.

---

## TP 10 - Bilan des tests de performance et de securite

### 1. Objectif

Construire, tester, deployer et securiser une API REST de detection
de fraude utilisant un modele de Machine Learning.

Technologies : Python, FastAPI, Flask, Pydantic, scikit-learn,
Uvicorn, HTTPS et Docker.

### 2. Mesures de performance

Résultats du compte rendu PDF du 23 décembre 2026 (1 200 requêtes réussies sur 1 200) :

| Configuration | Clients | Succès | Débit (req/s) | Médiane (ms) | p95 (ms) |
|---|---:|---:|---:|---:|---:|
| Chargement initial | 1 | 200/200 | 6,79 | 139,4 | 243,5 |
| Rechargement par appel | 1 | 200/200 | 1,86 | 528,5 | 831,8 |
| 1 processus | 20 | 400/400 | 8,12 | 2 371,2 | 3 104,0 |
| 2 processus | 20 | 400/400 | 15,70 | 1 233,5 | 2 021,6 |

Les valeurs de l'ancien README (médianes 2 065,9 et 2 103,3 ms, débit de 9 req/s dans les deux configurations concurrentes) diffèrent de cette série. Leur provenance reste à vérifier dans le fichier de benchmark original ; elles ne sont pas mélangées aux mesures du PDF.

### 3. Sécurité et limites des preuves

| Contrôle | Résultat documenté dans le PDF |
|---|---|
| HTTPS | Certificat refusé sans autorité de test ; TLS 1.3 avec autorité de confiance |
| Authentification | Routes protégées : 401 sans clé, 200 avec clé valide |
| Secrets | Clé fournie au lancement, exclusions Git et Docker ; absence de secret dans l'image à vérifier sur les artefacts |
| Validation | Six entrées invalides : 422 ; témoin sans schéma : nuit=7 accepté |
| Débit | 60 réponses 200 et 40 réponses 429 sur 100 appels en 8,93 s |
| Erreurs | Panne simulée : 500 générique sans trace Python côté client |
| Privilèges | Utilisateur app, UID 10001 ; écriture dans models/ refusée |
| Journalisation | Événements structurés sans clé ni corps de requête, selon le compte rendu |

Les démonstrations d'interception et de dictionnaire ne sont pas attestées par le PDF. Les contrôles TLS et d'authentification constituent des preuves fonctionnelles distinctes, pas des preuves de ces démonstrations. Le témoin root est un conteneur isolé sans serveur ni secret.

### 4. Résultat de prédiction

Le dossier de Mme Benali donne une probabilité de 0,8899 avec le modèle 1.0.0. Le dernier journal de travail annonce 40 tests réussis et un rapport de six pages avec cinq captures ; ces éléments restent à vérifier sur les artefacts finaux.

### 7. Questions du compte rendu

#### Question 1

**Pour montant=abc, Flask a répondu 500 et FastAPI 422 (étape 2). Lequel aide le développeur de l'application cliente, et pourquoi ?**

FastAPI aide davantage le développeur de l'application cliente grâce à la validation automatique des données avec Pydantic.

Dans notre expérimentation, la valeur abc a été envoyée à la place d'un montant numérique.

| Framework | Code HTTP | Signification |
| --- | ---: | --- |
| Flask | 500 | Erreur interne du serveur |
| FastAPI | 422 | Données incompatibles avec le schéma attendu |

Dans l'application Flask du TP, l'entrée invalide provoque une erreur non correctement interceptée pendant le traitement.

Dans FastAPI, Pydantic détecte automatiquement que la valeur fournie ne correspond pas au type numérique attendu.

Le code HTTP 422 permet d'indiquer au développeur que la requête doit être corrigée.

FastAPI fournit également des informations structurées permettant d'identifier le champ incorrect et la nature de l'erreur.

Cette validation facilite le développement des applications clientes et améliore la robustesse de l'API.

Flask peut aussi retourner une erreur adaptée si une validation et une gestion des exceptions sont correctement implémentées.

#### Question 2

**Expliquez la différence entre les codes 404, 405 et 422 obtenus à l'étape 4.**

Ces trois codes représentent différentes catégories d'erreurs liées aux requêtes HTTP.

| Code HTTP | Signification | Exemple |
| --- | --- | --- |
| 404 | Not Found | Appel d'une route inexistante |
| 405 | Method Not Allowed | Utilisation d'une méthode HTTP non autorisée sur une route existante |
| 422 | Unprocessable Content | Données ne respectant pas le schéma attendu |

Le code 404 indique que la ressource demandée n'a pas été trouvée.

Le code 405 indique que la route existe, mais que la méthode HTTP utilisée n'est pas acceptée.

Par exemple, envoyer une requête GET vers un point de terminaison défini uniquement en POST peut provoquer une erreur 405.

Le code 422 indique que les données de la requête ne peuvent pas être traitées conformément aux règles de validation.

Par exemple, la valeur montant=abc ou l'absence d'un champ obligatoire peut provoquer une erreur 422 dans notre API FastAPI.

Ces codes permettent au développeur de distinguer une erreur de navigation, une erreur de méthode HTTP et une erreur de validation des données.

#### Question 3

**Donnez vos deux médianes de l'étape 6 et leur rapport. Pourquoi les cinq tests de l'étape 5 passent-ils quand même avec main_lent.py ? Quel type de test aurait détecté le problème ?**

Les mesures du PDF sont de 139,4 ms (p95 : 243,5 ms) avec chargement unique et de 528,5 ms (p95 : 831,8 ms) avec rechargement par appel. Le rapport est 528,5 / 139,4 ≈ 3,79, soit une augmentation d'environ 279 % et un écart de 389,1 ms.

Les cinq tests de l'étape 5 vérifient principalement le fonctionnement de l'API :

- La disponibilité du service.
- La validité des réponses.
- Le fonctionnement des points de terminaison.
- Le traitement des données.
- La gestion des erreurs.

La version main_lent.py peut produire des réponses correctes tout en ayant de mauvaises performances.

Les tests fonctionnels ne détectent pas nécessairement une augmentation du temps d'exécution s'ils ne vérifient aucun seuil de latence.

Pour détecter ce problème, il faudrait utiliser des tests de performance, des benchmarks ou des tests de charge.

Ces tests devraient mesurer notamment :

- La latence médiane.
- Les percentiles p95 et p99.
- Le débit.
- La consommation de mémoire.
- Le comportement sous charge concurrente.

Il est recommandé de charger le modèle une seule fois au démarrage de l'application.

#### Question 4

**Donnez vos deux débits de l'étape 7. Avec --workers 2, la limite de 60 requêtes par minute de l'étape 13 est-elle encore respectée exactement ? Pourquoi ?**

Nos tests de concurrence ont utilisé 400 requêtes avec 20 clients simultanés.

Selon le PDF, le débit passe de 8,12 à 15,70 req/s, soit un facteur d'environ 1,93. Les médianes sont respectivement 2 371,2 et 1 233,5 ms. Ce gain dépend de la machine et de la charge.

Concernant la limitation du débit, le compteur utilisé dans notre API est conservé dans la mémoire du processus.

Avec deux workers, chaque processus possède son propre espace mémoire et donc son propre compteur.

La limite de 60 requêtes par minute ne constitue plus nécessairement une limite globale pour l'ensemble du service.

Une même clé API pourrait théoriquement cumuler jusqu'à 120 requêtes acceptées par minute si ses requêtes sont réparties entre deux compteurs indépendants sur une même fenêtre.

Pour garantir une limite globale, il faudrait utiliser :

- Un stockage partagé, par exemple Redis.
- Un mécanisme de limitation centralisé.
- Une passerelle API ou un reverse proxy configuré à cet effet.

Cette limite doit être appliquée de manière cohérente entre tous les workers et tous les replicas.

#### Question 5

**L'espion de l'étape 9 a lu la clé admin. Une clé de 43 caractères aléatoires aurait-elle été protégée en HTTP ? Que faut-il donc toujours combiner ?**

Non, une clé API forte de 43 caractères aléatoires ne serait pas protégée contre l'interception si elle était transmise par HTTP non chiffré.

La longueur et le caractère aléatoire d'une clé renforcent sa résistance aux tentatives de devinette.

Cependant, HTTP ne garantit pas la confidentialité des informations échangées.

Le risque d'exposition de la clé en HTTP est théorique ici : le PDF ne documente pas de capture d'interception.

HTTPS utilise TLS afin de protéger les communications contre la lecture et la modification pendant leur transmission.

Il protège également l'identité du serveur lorsque son certificat est correctement vérifié par le client.

Il faut donc combiner :

- Une clé API longue et difficile à deviner.
- HTTPS avec une validation correcte du certificat.
- Une gestion sécurisée des secrets.
- La rotation et la révocation des clés lorsque nécessaire.
- Une limitation des tentatives d'authentification.

Une authentification forte ne remplace pas le chiffrement des communications.

Inversement, HTTPS ne remplace pas une authentification et une autorisation correctement configurées.

#### Question 6

**À l'étape 10, les 14 essais reçoivent 401 avant d'être comptés par limiter_debit. Un attaquant peut donc essayer des millions de clés. Proposez une protection.**

Les 14 tentatives sont le scénario de l'énoncé ; le PDF confirme des refus 401, mais pas l'exécution du dictionnaire complet.

Cependant, la limitation du débit intervient après la vérification de la clé API.

Les tentatives d'authentification rejetées ne sont donc pas prises en compte par ce compteur.

Cette configuration présente une faiblesse, car elle ne limite pas les tentatives répétées d'authentification.

La solution consiste à mettre en place une protection supplémentaire avant ou au niveau de l'authentification.

Parmi les mesures recommandées :

- Limiter les tentatives d'authentification par adresse IP ou identité appropriée.
- Compter également les requêtes ayant échoué avec HTTP 401.
- Appliquer un délai progressif en cas d'échecs répétés.
- Configurer une limitation globale du trafic entrant.
- Détecter les comportements anormaux.
- Déclencher des alertes de sécurité.
- Utiliser des clés API fortes et leur appliquer une politique de rotation.

Une limitation centralisée avec Redis ou une passerelle API permettrait de partager les compteurs entre les différents workers.

Il faut également éviter les mécanismes de blocage excessifs qui pourraient empêcher les utilisateurs légitimes d'accéder au service.

Ces protections complètent la limitation de 60 requêtes par minute appliquée aux clients correctement authentifiés.

#### Question 7

**Pourquoi .env figure-t-il à la fois dans .gitignore et dans .dockerignore ? Où placer la clé en production ?**

Le fichier `.env` est utilisé pour stocker localement des variables d'environnement, notamment des informations sensibles comme les clés API.

Les deux fichiers d'exclusion ont des objectifs distincts.

| Fichier | Rôle |
| --- | --- |
| .gitignore | Empêcher l'ajout accidentel du fichier .env dans le dépôt Git |
| .dockerignore | Exclure le fichier .env du contexte de construction Docker |

Sans `.gitignore`, le fichier .env pourrait être enregistré dans l'historique Git et publié sur un dépôt distant.

Sans `.dockerignore`, il pourrait être transmis au moteur de construction Docker et éventuellement être copié dans une couche de l'image.

Même si un fichier sensible est supprimé dans une instruction ultérieure du Dockerfile, son contenu peut rester présent dans une couche précédente.

En production, la clé doit être fournie au moment du déploiement et non intégrée directement au code source ou à l'image.

Les solutions possibles sont :

- Un gestionnaire de secrets.
- Docker Secrets.
- Un mécanisme de gestion des secrets Kubernetes correctement sécurisé.
- Les variables et secrets protégés de la plateforme de déploiement.
- Un fichier secret monté avec des permissions restrictives.

Il ne faut jamais publier la valeur réelle de la clé dans Git, dans les images Docker ou dans les journaux d'application.

Le fichier `.gitignore` ne retire pas automatiquement les secrets déjà présents dans l'historique. En cas d'exposition, il faut notamment révoquer ou remplacer les clés concernées.

#### Question 8

**Le brouillon a renvoyé une probabilité pour nuit = 7 (étape 12). Pourquoi est-ce plus dangereux qu'une erreur 500 ?**

Dans notre problème de détection de fraude, la variable `nuit` est une variable binaire.

Ses seules valeurs autorisées sont :

- 0 : transaction effectuée pendant la journée.
- 1 : transaction effectuée pendant la nuit.

La valeur 7 est donc invalide du point de vue métier.

Toutefois, le modèle peut accepter cette valeur numérique et calculer une probabilité sans produire d'erreur technique.

Cette situation est dangereuse, car une application cliente peut considérer la prédiction comme valide alors qu'elle repose sur une donnée incohérente.

Une erreur HTTP 500 est visible et signale que le traitement a échoué.

Une prédiction obtenue à partir d'une entrée invalide peut au contraire passer inaperçue et être utilisée dans une décision métier.

Le PDF confirme une réponse 200 avec nuit=7 pour le témoin sans schéma et six réponses 422 pour la version sécurisée. Le détail des six réponses du brouillon reste à vérifier.

La version sécurisée utilise Pydantic pour contrôler les types et les contraintes métier des variables.

Il faut notamment vérifier que :

- Le montant respecte les contraintes définies.
- L'ancienneté possède une valeur valide.
- La fréquence des transactions est cohérente.
- La variable nuit vaut uniquement 0 ou 1.

La validation syntaxique des types ne suffit donc pas.

Il faut également appliquer une validation sémantique permettant de garantir que les valeurs sont pertinentes pour le problème métier.

#### Question 9

**Parmi les huit pratiques, lesquelles sont assurées par le code de l'API, et lesquelles par la façon de la déployer (serveur, conteneur, réseau) ?**

Les huit pratiques de sécurité étudiées dans ce TP peuvent être réparties entre la sécurité applicative et la sécurité de l'infrastructure.

| Pratique | Couche principale | Moyens utilisés |
| --- | --- | --- |
| HTTPS | Serveur et réseau | TLS et certificat |
| Authentification par clé API | Code de l'API | Vérification de X-API-Key |
| Gestion des secrets | Code et déploiement | Variables d'environnement et exclusions Git/Docker |
| Validation des entrées | Code de l'API | Pydantic et contraintes métier |
| Limitation du débit | Code ou infrastructure | Rate limiting, Redis ou passerelle API |
| Messages d'erreur discrets | Code et serveur | Gestion des exceptions et debug désactivé |
| Exécution sans privilèges | Conteneur | Utilisateur non-root dans le Dockerfile |
| Journalisation sécurisée | Code et infrastructure | Journaux structurés et protection des informations sensibles |

Les résultats documentés figurent dans le tableau de sécurité ci-dessus. Le conteneur sécurisé utilise l'utilisateur app (UID 10001 selon le PDF) et refuse l'écriture dans le répertoire du modèle. La panne simulée renvoie une erreur générique ; les tailles de traces de l'ancien README ne sont pas confirmées par le PDF.

Le principe du moindre privilège permet de réduire l'impact d'une éventuelle compromission.

Enfin, les journaux doivent être protégés, car les résultats de prédiction et les identifiants peuvent également constituer des informations sensibles.

La sécurité de l'API repose donc sur plusieurs couches complémentaires.

Aucune protection isolée ne permet de garantir la sécurité complète de l'application.

### 8. Conclusion du compte rendu

Ce TP a permis de développer, tester, optimiser, conteneuriser et sécuriser une API REST destinée à la détection de fraude bancaire.

Les tests ont permis de comparer Flask et FastAPI, de mesurer les temps de réponse et d'étudier le comportement de plusieurs processus.

Les expérimentations ont également présenté les risques associés aux communications non chiffrées, aux clés faibles, aux entrées invalides, aux erreurs détaillées et aux conteneurs exécutés avec des privilèges excessifs.

Les protections mises en place améliorent la robustesse de l'API grâce à HTTPS, Pydantic, l'authentification, la limitation du débit et l'exécution sans privilèges root.

La version sécurisée a produit une prédiction valide avec le modèle déployé :

- Code HTTP : 200.
- Fraude : true.
- Probabilité : 0.8899.
- Version du modèle : 1.0.0.

Certaines améliorations restent nécessaires avant une utilisation réelle en production, notamment le partage des compteurs de débit, la limitation des tentatives d'authentification et la gestion centralisée des secrets.

Ce TP montre que le déploiement d'un modèle de Machine Learning exige non seulement des performances prédictives satisfaisantes, mais aussi une API fiable, sécurisée, reproductible et correctement supervisée.

---

## TP 11 - Projet fraude : modele + API REST + applications web et mobile

### API (dossier api/, port 8000)

    cd api
    pip install -r requirements.txt
    uvicorn api.main:app --host 0.0.0.0 --port 8000 --env-file .env

Ou dans un conteneur, depuis tp11-projet :

    docker build -t fraude-api:tp11 api
    docker run -d --name fraude-tp11 -p 8000:8000 --env-file api/.env fraude-api:tp11

Creer api/.env avec API_KEY et ORIGINES_WEB.
Configurer une clé de démonstration locale dans .env ; ne pas publier de clé réelle.
Les origines web autorisees sont http://localhost:8081,http://localhost:8082.

Ne pas commiter le fichier .env.
Apres toute modification de .env, redemarrer l'API.

Verification CORS depuis api/ :

    python verifier_cors.py

### Applications web

Installer les dependances Flask et Django :

    pip install flask "django>=5.2,<5.3" requests python-dotenv

#### Flask

    flask --app web_flask/app run --port 5000

#### Django

    cd web_django
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver 8080

Historique Django : http://localhost:8080/admin/

### Applications mobiles

Parcours déclarés dans le README : Flutter et React Native ; exécution et tests physiques à confirmer dans les artefacts.

#### Flutter

    cd app_fraude
    flutter pub get
    flutter run -d web-server --web-hostname localhost --web-port 8082

Configuration : lib/config.dart

#### React Native

    cd app_mobile
    npm ci
    npx expo start --clear --lan --port 8081

Configuration : src/config.js

Pour Chrome, utiliser http://localhost:8000.
Pour un telephone reel, utiliser l'adresse IPv4 du PC.
Connecter les deux appareils au meme reseau Wi-Fi.
Scanner le QR code avec Expo Go.

### Contrat API

POST /v1/predict
En-tete : X-API-Key

Envoi :
{montant, anciennete, freq_24h, nuit}

Reponse :
{fraude, probabilite, version_modele, id_requete}

Test : Mme Benali (1800, 30, 4, 1)
Probabilite : 0.8899
Verdict : Fraude probable
Version du modele : 1.0.0

### Ports

- 8000 : FastAPI
- 5000 : Flask
- 8080 : Django
- 8081 : React Native / Expo
- 8082 : Flutter Web
- 8998 : Serveur muet

### Serveur muet

    python muet.py

### Tracabilite Docker

    docker logs fraude-tp11

### Environnement utilise

- Windows
- Python 3.11 (local)
- Python 3.12 (Docker)
- Docker 29.9.3
- Django 5.2.20
- Flutter 3.50.1
- Dart 3.14.0
- Node.js 26.13.0
- npm 11.20.0
- Expo SDK 58
- iPhone avec Expo Go

---

## Questions du compte rendu - TP11

### Question 1

**Avec la version 1 du site Flask, un montant de -5 donne un verdict. Pourquoi le modèle ne proteste-t-il pas ? À quels endroits du projet vérifie-t-on maintenant les données ?**

#### Réponse

Le modèle de Machine Learning Random Forest traite les valeurs numériques qui lui sont transmises. Il ne connaît pas automatiquement les règles métier du domaine bancaire.

Un montant négatif est une valeur numérique valide pour le modèle, même s'il est incohérent dans le contexte de notre application.

Dans la première version de Flask, le montant -5 était transmis directement au modèle sans vérification des bornes. Le modèle produisait donc une prédiction malgré la valeur incorrecte.

Dans notre projet, les données sont désormais contrôlées à plusieurs niveaux :

- Flask V2 : vérification explicite des types et des bornes avant la prédiction.
- Django : validation des champs du formulaire dans forms.py.
- FastAPI : validation automatique avec Pydantic.
- Flutter et React Native : gestion des saisies incorrectes et des erreurs retournées par l'API.

Cette validation à plusieurs niveaux permet de garantir la cohérence des données et d'éviter les prédictions fondées sur des entrées invalides.

### Question 2

**Le site Flask charge model.pkl, le site Django appelle l'API. Comparez les deux approches quand une nouvelle version du modèle est livrée.**

#### Réponse

Dans Flask, le modèle model.pkl est chargé directement par l'application. Le site web et le modèle sont donc fortement liés.

Lorsqu'une nouvelle version du modèle est disponible, il faut remplacer le fichier model.pkl utilisé par Flask, puis redémarrer ou redéployer l'application afin de charger cette nouvelle version.

Dans Django, le modèle est hébergé dans une API FastAPI indépendante. Django transmet les caractéristiques de la transaction à l'API et récupère le résultat sous forme de JSON.

Lorsqu'une nouvelle version du modèle est livrée, il suffit de mettre à jour et de redéployer l'API. Le site Django ne nécessite aucune modification tant que le contrat de communication reste compatible.

Les avantages de l'approche par API sont :

- Séparation entre le modèle et les interfaces.
- Centralisation des prédictions.
- Maintenance simplifiée.
- Mise à jour indépendante du modèle.
- Utilisation du même modèle par plusieurs applications.
- Meilleure traçabilité des versions.

L'approche utilisée par Django est donc particulièrement adaptée à une architecture MLOps.

### Question 3

**Dans Django, à quoi servent models.py, forms.py, views.py, urls.py et admin.py ? Que garde la base du site que le journal de l'API ne garde pas, et pourquoi ?**

#### Réponse

Les différents fichiers Django possèdent des responsabilités distinctes :

| Fichier | Rôle |
|---|---|
| models.py | Définit la structure des données enregistrées dans la base SQLite. |
| forms.py | Définit les formulaires et valide les données saisies. |
| views.py | Traite les requêtes, appelle FastAPI, enregistre les résultats et affiche la réponse. |
| urls.py | Associe les adresses URL aux vues Django. |
| admin.py | Configure l'interface d'administration et la consultation de l'historique. |

Dans notre projet, la base SQLite conserve notamment :

- La date de vérification.
- Le montant de la transaction.
- L'ancienneté du compte.
- Le nombre d'opérations sur 24 heures.
- L'indication d'une opération nocturne.
- Le verdict de fraude.
- La probabilité de fraude.
- La référence de la requête.

Le journal de l'API conserve principalement les informations techniques nécessaires à la surveillance du service :

- L'identifiant de la requête.
- La version du modèle.
- La probabilité calculée.
- La durée du traitement.

La base Django permet donc de conserver un historique métier détaillé, tandis que les journaux de FastAPI servent principalement à la supervision technique et à la traçabilité.

### Question 4

**Pourquoi l'application dans le navigateur (ports 8081 et 8082) a-t-elle besoin de CORS, alors que le site Django ou l'application sur un téléphone n'en ont pas besoin ? Que faire si une nouvelle page web tourne sur le port 8090 ?**

#### Réponse

CORS signifie Cross-Origin Resource Sharing.

Les navigateurs appliquent une politique de sécurité appelée Same-Origin Policy, qui limite les communications entre des origines différentes.

Une origine est définie par le protocole, le nom d'hôte et le port.

Dans notre projet :

- React Native Web utilise le port 8081.
- Flutter Web utilise le port 8082.
- FastAPI utilise le port 8000.

Ces ports différents constituent des origines différentes. FastAPI doit donc autoriser explicitement les origines des applications web.

Django appelle FastAPI depuis son serveur Python avec la bibliothèque requests. Cette communication serveur à serveur n'est pas soumise aux restrictions CORS du navigateur.

De même, une application mobile native utilisant son client HTTP n'est généralement pas soumise à cette politique de sécurité des navigateurs.

Si une nouvelle application web fonctionne sur le port 8090, il faut ajouter son origine dans la variable ORIGINES_WEB du fichier api/.env :

    ORIGINES_WEB=http://localhost:8081,http://localhost:8082,http://localhost:8090

Il faut ensuite relancer l'API avec cette configuration. Dans le cas de Docker, il faut recréer le conteneur avec le fichier .env actualisé.

CORS ne remplace cependant pas l'authentification ni les autres mécanismes de sécurité de l'API.

### Question 5

**Que désigne localhost dans l'émulateur Android ? Pourquoi 10.0.2.2 échoue-t-il dans Chrome, et comment kIsWeb règle-t-il le problème ? Quelle adresse met-on pour un vrai téléphone ?**

#### Réponse

Dans un émulateur Android, localhost désigne l'émulateur lui-même et non l'ordinateur sur lequel FastAPI est exécutée.

L'adresse spéciale 10.0.2.2 permet à l'émulateur Android standard d'accéder à l'ordinateur hôte.

Dans Chrome sur l'ordinateur, cette adresse spéciale n'est généralement pas accessible, car elle appartient au mécanisme réseau de l'émulateur Android.

Pour résoudre ce problème, Flutter utilise la constante kIsWeb :

    const urlApi = kIsWeb
        ? 'http://localhost:8000'
        : 'http://10.0.2.2:8000';

Lorsque Flutter est exécuté dans un navigateur, kIsWeb vaut true et l'application utilise localhost.

Lorsque Flutter est exécuté dans un émulateur Android, kIsWeb vaut false et l'application utilise 10.0.2.2.

Pour un véritable téléphone, il faut utiliser l'adresse IP locale de l'ordinateur qui héberge FastAPI.

Dans notre réalisation, React Native a été testé sur un iPhone réel avec Expo Go en utilisant l'adresse :

    http://192.168.1.109:8000

Le téléphone et l'ordinateur étaient connectés au même réseau Wi-Fi.

L'adresse IP doit être adaptée si elle change. Pour un appareil physique utilisant Flutter, il faut également adapter la configuration à l'adresse IP réelle de l'ordinateur.

### Question 6

**Pourquoi teste-t-on la couche service (étape 12) avant d'écrire l'écran ? Que se passerait-il au cas 5 sans délai d'attente ?**

#### Réponse

La couche service est responsable de la communication entre l'application mobile et FastAPI.

Elle assure notamment :

- La construction des requêtes HTTP.
- L'envoi de la clé API.
- La transmission des données JSON.
- La récupération et l'interprétation des réponses.
- La gestion des codes d'erreur HTTP.
- La gestion des problèmes réseau.
- La gestion du délai d'attente.

Tester cette couche indépendamment de l'interface graphique permet d'identifier plus facilement les erreurs de communication et de vérifier que le contrat de l'API est respecté.

Dans le cas 5, le serveur muet accepte la connexion mais ne renvoie aucune réponse.

Sans délai d'attente, l'application pourrait rester dans l'état de chargement pendant une durée indéterminée, jusqu'à une éventuelle interruption réseau.

Dans notre projet, un délai maximal de huit secondes est configuré dans les services Flutter et React Native.

Lorsque ce délai est dépassé, l'application affiche :

    Le service ne repond pas, reessayez.

L'utilisateur peut ensuite effectuer une nouvelle tentative.

### Question 7

**Citez les quatre états de l'écran et expliquez pourquoi le bouton est désactivé pendant l'appel.**

#### Réponse

Les quatre états de l'interface mobile sont :

| État | Description |
|---|---|
| Initial | Le formulaire est disponible et aucune prédiction n'est affichée. |
| Chargement | Une requête est en cours et un indicateur de chargement est affiché. |
| Succès | Le verdict, la probabilité, la version du modèle et la référence sont affichés. |
| Erreur | Un message explicite informe l'utilisateur du problème rencontré. |

Pendant l'appel à FastAPI, le bouton Verifier est temporairement désactivé.

Cette désactivation permet :

- D'éviter les clics multiples.
- D'empêcher les requêtes simultanées inutiles.
- De limiter la surcharge du serveur.
- De réduire le risque de résultats incohérents.
- D'améliorer l'expérience utilisateur.

Le bouton redevient disponible lorsque la requête se termine, qu'elle réussisse ou qu'elle échoue.

Ces quatre états ont été implémentés dans Flutter et React Native.

### Question 8

**À l'étape 15, l'API est passée d'uvicorn à un conteneur sans modification des applications. Qu'est-ce qui l'a rendu possible ?**

#### Réponse

Cette migration a été rendue possible grâce à la stabilité du contrat de l'API et à la séparation entre les applications clientes et le service de prédiction.

Avant la conteneurisation, FastAPI était exécutée directement avec Uvicorn.

Après la conteneurisation, Uvicorn continue à exécuter FastAPI, mais à l'intérieur d'un conteneur Docker.

Les éléments suivants restent identiques :

- Le port 8000.
- L'adresse utilisée par les applications.
- L'endpoint POST /v1/predict.
- L'en-tête X-API-Key.
- Le format JSON des données envoyées.
- Le format JSON des réponses.
- Les règles de validation.
- Le modèle de prédiction.

Docker expose le port du conteneur sur le port 8000 de l'ordinateur grâce à l'option -p 8000:8000.

Les applications continuent donc à communiquer avec la même interface réseau, indépendamment de l'environnement interne d'exécution.

Cette compatibilité a été vérifiée avec Flutter, React Native et Django.

### Question 9

**La clé `CLE_DEMO` est lue par Django dans .env, mais écrite dans la configuration de l'application mobile. Dans quel cas reste-t-elle secrète ? Que mettre en place pour une application grand public ?**

#### Réponse

Dans Django, la clé API est conservée côté serveur. Elle n'est pas directement transmise au navigateur de l'utilisateur.

Elle peut donc rester secrète si le fichier .env est correctement protégé, si les journaux ne l'exposent pas et si elle n'est pas déposée dans Git.

Dans Flutter et React Native, la clé est intégrée au code ou aux fichiers de configuration de l'application.

Une personne possédant l'application peut potentiellement analyser son contenu et récupérer cette clé. Elle ne doit donc pas être considérée comme un véritable secret.

Dans notre projet, `CLE_DEMO` est uniquement une clé de démonstration pédagogique.

Pour une application destinée au grand public, il faudrait mettre en place :

- Une authentification individuelle des utilisateurs.
- Un système OAuth 2.0 ou OpenID Connect adapté aux applications mobiles.
- Des jetons d'accès à durée de vie limitée.
- Un contrôle des autorisations côté serveur.
- Une communication HTTPS sécurisée.
- Une limitation du nombre de requêtes.
- Une gestion sécurisée des secrets côté serveur.
- Une surveillance des accès et des tentatives abusives.

Les clés privées et les secrets permanents ne doivent pas être intégrés dans une application distribuée au public.

### Question 10

**Android refuse le HTTP en clair par défaut. Que faut-il changer avant de publier l'application, côté API et côté application ?**

#### Réponse

Le protocole HTTP transmet les données sans chiffrement. Les informations échangées peuvent donc être interceptées sur le réseau.

Dans notre environnement pédagogique local, HTTP a été utilisé pour faciliter les tests de communication avec FastAPI.

Pour une publication en production, il faut sécuriser les communications avec HTTPS.

Côté API :

- Déployer FastAPI sur un serveur accessible.
- Configurer un nom de domaine.
- Installer un certificat TLS valide et reconnu.
- Configurer HTTPS directement ou derrière un reverse proxy.
- Protéger les secrets et les accès à l'API.
- Rediriger ou désactiver les accès HTTP non sécurisés.

Côté application :

- Remplacer les adresses HTTP par des adresses HTTPS.
- Supprimer les autorisations temporaires permettant le HTTP en clair.
- Vérifier la validité des certificats TLS.
- Conserver les mécanismes de validation des certificats.
- Utiliser une authentification adaptée à la production.

Exemple d'adresse de production :

    https://api.exemple.com

HTTPS permet de protéger la confidentialité et l'intégrité des échanges, notamment les données bancaires et les informations d'authentification.

---

### Conclusion générale

Ce TP11 nous a permis de construire une architecture complète de détection de fraude bancaire associant un modèle de Machine Learning, une API REST et plusieurs interfaces web et mobiles.

Nous avons réalisé les applications Flask et Django, ainsi que les deux parcours mobiles Flutter et React Native.

L'application React Native a également été testée sur un véritable iPhone avec Expo Go.

La conteneurisation de FastAPI avec Docker a permis de démontrer l'indépendance entre le service de prédiction et les applications clientes.

Le scénario de référence de Mme Benali retourne une probabilité de fraude de 0.8899 avec la version 1.0.0 du modèle.

Les huit scénarios de robustesse ont été réalisés, notamment les données invalides, la mauvaise clé API, l'indisponibilité du conteneur, le serveur muet, l'absence de CORS et la perte de connexion sur téléphone.

Le README d'origine annonce un projet versionné avec Git et 60 captures d'écran ; leur présence reste à vérifier dans le dépôt.

Ce travail illustre les principes du MLOps : déploiement, reproductibilité, séparation des composants, validation, sécurité, supervision et traçabilité.

