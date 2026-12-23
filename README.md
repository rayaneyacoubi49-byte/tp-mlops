# TP MLOps - Deploiement d'applications intelligentes

Travaux pratiques 1 a 11, environnement Windows.
Le depot conserve le code, les workflows, les modeles, les mesures et les commits precedents.

- TP1 a TP8 : scripts, DVC, MLflow, automatisation, AutoML et explicabilite.
- TP9 : fraude-api, deploiement Kubernetes.
- TP10 : tp10-api, API REST et securisation.
- TP11 : tp11-projet, Flask, Django, React Native et Docker.

## Donnees
Le jeu de transactions est genere pour les TP, sans identifiants personnels.
data/transactions.csv reste gere par DVC. Pour recuperer la version exacte sur une autre machine, une copie sans modification est fournie dans data/dvc-snapshot/transactions.csv :
    Copy-Item data/dvc-snapshot/transactions.csv data/transactions.csv
L'empreinte MD5 doit etre 21e203794a21e494f757ce4d886c6265, comme dans data/transactions.csv.dvc. Le pipeline peut etre relance a partir de cette version. Le stockage DVC local n'est pas publie sur GitHub.

Les environnements virtuels, caches, secrets, bases d'execution et node_modules ne sont pas versionnes. Pour lancer TP10 ou TP11, consulter le README du dossier correspondant.
