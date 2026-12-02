import joblib
import pandas as pd

from prefect import flow, task, get_run_logger
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

AUTORISEES = {
    'montant',
    'anciennete',
    'freq_24h',
    'nuit'
}


@task
def expliquer(fichier_modele, fichier_donnees):
    modele = joblib.load(fichier_modele)
    df = pd.read_csv(fichier_donnees)

    X = df.drop(columns='fraude')
    y = df['fraude']

    _, Xte, _, yte = train_test_split(
        X, y, test_size=0.25, random_state=42
    )

    r = permutation_importance(
        modele,
        Xte,
        yte,
        scoring='f1',
        n_repeats=5,
        random_state=0
    )

    return pd.Series(
        r.importances_mean,
        index=X.columns
    ).sort_values(ascending=False)


@task
def controler(importances):
    logger = get_run_logger()

    logger.info('Importances des variables :\n%s', importances)

    inconnues = set(importances.index) - AUTORISEES

    if inconnues:
        raise ValueError(
            f'Garde-fou 1 : variables interdites detectees : {inconnues}'
        )

    positives = importances.clip(lower=0)
    total = positives.sum()

    if total <= 0:
        raise ValueError('Importances positives nulles : modele suspect')

    part_max = positives.max() / total

    logger.info('Part de la variable dominante : %.1f%%', part_max * 100)

    if part_max > 0.60:
        raise ValueError(
            f'Garde-fou 2 : variable dominante = {part_max:.1%} (> 60%)'
        )

    logger.info('Garde-fous OK : importances plausibles')
    return True


@flow(name='controle-explicabilite', log_prints=True)
def controle(
    fichier_modele='models/model.pkl',
    fichier_donnees='data/transactions.csv'
):
    importances = expliquer(fichier_modele, fichier_donnees)
    controler(importances)


if __name__ == '__main__':
    import sys

    modele = sys.argv[1] if len(sys.argv) > 1 else 'models/model.pkl'
    donnees = sys.argv[2] if len(sys.argv) > 2 else 'data/transactions.csv'

    controle(modele, donnees)
