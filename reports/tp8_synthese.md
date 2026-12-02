# TP8 - Explicabilite, equite et gouvernance des modeles

## 1. Objectif

Ce TP vise a comprendre les predictions du systeme de detection de fraude, comparer plusieurs methodes d'explicabilite, identifier les biais et les fuites de donnees, puis ajouter des controles automatiques avec Prefect.

## 2. Modele de reference

Le modele de reference est une foret aleatoire entrainee sur le jeu transactions.csv.

Performances sur le jeu de test (1 250 transactions) :

| Metrique | Resultat |
|---|---:|
| F1-score | 0.8636 |
| Precision | 0.8769 |
| Rappel | 0.8507 |

Ces resultats constituent la reference pour les comparaisons.

## 3. Comparaison des methodes d'explicabilite

| Methode | Outil | Type d'explication | Observation |
|---|---|---|---|
| SHAP | Python | Contributions locales et globales | Montant, anciennete, nuit et frequence influencent les predictions. |
| LIME | Python | Regles locales approximatives | Produit des regles interpretable pour expliquer une prediction individuelle. |
| EBM | InterpretML | Contributions additives | Modele interpretable avec contributions par variable. |
| Explain Prediction / Explain Model | Orange | Explications locales et globales | Exploration graphique sans programmation. |
| SHAP contributions | H2O XGBoost | Contributions locales et globales | Explication d'un modele XGBoost entraine avec H2O AutoML. |

Les methodes ne produisent pas toutes la meme grandeur. Les contributions EBM et H2O exprimees en log-cotes ne doivent pas etre comparees directement aux probabilites ou aux valeurs SHAP.

### Resultats SHAP et importance globale

Les importances moyennes SHAP obtenues sont :

| Variable | Importance SHAP moyenne absolue |
|---|---:|
| montant | 0.1155 |
| anciennete | 0.0578 |
| nuit | 0.0572 |
| freq_24h | 0.0555 |

Le montant est la variable la plus influente dans l'explication globale du modele.

Les importances par permutation donnent egalement le montant en premiere position.

### Explication locale : Mme Benali

Le cas etudie correspond a une transaction de 1 800 MAD, avec une anciennete de 30 mois, quatre transactions recentes et une transaction effectuee la nuit.

Les methodes locales montrent que plusieurs variables contribuent a la prediction. Les resultats numeriques different selon le modele et la methode d'explication.

Pour H2O XGBoost :

- Probabilite predite de fraude : 0.897.
- Contribution du montant : +1.376.
- Contribution de l'anciennete : +0.738.
- Contribution de la frequence : -0.717.
- Contribution de la nuit : +3.235.
- Terme de biais : -2.463.

Ces contributions sont exprimees en log-cotes et non en probabilites.

## 4. Courbes PDP et ICE

Les graphiques PDP et ICE permettent d'observer l'effet d'une variable sur les predictions du modele.

Les variables montant et anciennete ont ete etudiees.

Ces graphiques aident a comprendre les tendances globales et les variations individuelles, mais ne demontrent pas de relation causale.

## 5. Detection de fuite de donnees

Une variable artificielle nommee statut_enquete a ete ajoutee au jeu de donnees. Elle est construite a partir de la cible fraude avec une forte correlation.

Resultats observes :

| Variable | Importance par permutation |
|---|---:|
| statut_enquete | 0.754 |
| montant | 0.285 |
| nuit | 0.056 |
| anciennete | 0.046 |
| freq_24h | 0.045 |

Le modele exploite fortement statut_enquete. Cette variable constitue une fuite de donnees, car elle contient une information directement liee a la cible.

Un score de performance eleve ne suffit donc pas a garantir qu'un modele est fiable.

## 6. Modeles interpretable et monotonie

Plusieurs alternatives ont ete comparees :

| Modele | F1-score |
|---|---:|
| Regression logistique avec montant brut | 0.7407 |
| Regression logistique avec log(montant) | 0.8593 |
| EBM | 0.8538 |
| Gradient Boosting monotone | 0.8527 |
| Foret aleatoire de reference | 0.8636 |

La transformation logarithmique du montant ameliore nettement la regression logistique.

L'EBM et le modele monotone obtiennent des performances proches de la foret aleatoire, tout en offrant des possibilites d'interpretation supplementaires.

## 7. Equite du modele

Les groupes A et B sont fictifs et servent uniquement a l'exercice.

| Indicateur | Groupe A | Groupe B |
|---|---:|---:|
| Taux d'alerte | 7.83 % | 15.06 % |
| Taux de fausses alertes | 1.08 % | 2.13 % |
| Rappel | 84.62 % | 85.51 % |

L'ecart entre les taux de fausses alertes est de 1.05 point de pourcentage.

Le rappel est relativement proche entre les deux groupes, mais le taux de fausses alertes du groupe B est plus eleve.

Ces resultats doivent etre interpretes avec prudence, car les groupes sont fictifs et ne representent pas une population reelle.

## 8. Garde-fous avec Prefect

Un flow Prefect a ete cree dans src/flow_xai.py.

Il calcule les importances par permutation et applique deux controles :

1. Refuser toute variable qui ne figure pas dans la liste autorisee : montant, anciennete, freq_24h et nuit.
2. Refuser un modele dont la variable dominante depasse 60 % de l'importance positive totale.

### Test du modele normal

- Les quatre variables sont autorisees.
- Part de la variable dominante : 44.2 %.
- Resultat : flow termine avec l'etat Completed.

### Test du modele avec fuite

- Variable interdite detectee : statut_enquete.
- Importance de cette variable : 0.7537.
- Resultat : flow termine avec l'etat Failed.

Le premier garde-fou a donc bien rejete le modele contenant une fuite de donnees.

Le deuxieme garde-fou a ete teste independamment avec quatre variables autorisees. Le montant representait 84.1 % de l'importance positive totale, depassant le seuil de 60 %. Prefect a correctement rejete le modele avec une erreur ValueError.

Le controle d'explicabilite a egalement ete integre dans flow_mlops.py, apres la validation du F1 et avant la notification.

## 9. Limites

- Les donnees proviennent d'un exercice et ne representent pas necessairement des transactions reelles.
- Les performances sur le jeu de test ne garantissent pas les memes resultats en production.
- SHAP et LIME expliquent le comportement du modele sans prouver une causalite.
- Les groupes utilises pour l'equite sont fictifs.
- Une fuite de donnees peut produire des performances artificiellement elevees.
- Toute alerte de fraude doit etre examinee par un humain avant une decision definitive.

## 10. Conclusion

Ce TP a permis de comparer plusieurs approches d'explicabilite locale et globale, d'etudier des modeles interpretable, de mesurer des ecarts entre groupes et de detecter une fuite de donnees.

Les resultats montrent qu'un modele performant doit aussi etre interpretable, controle et evalue sous l'angle de l'equite.

L'integration des garde-fous dans Prefect automatise une partie de cette verification et empeche notamment l'acceptation d'un modele utilisant une variable interdite.

L'explicabilite et la gouvernance constituent ainsi des elements importants d'un systeme MLOps fiable.

