"""Etape 6 uniquement. Recharge le meme modele a chaque prediction."""
from api.main import creer_api

app = creer_api(recharger=True)
