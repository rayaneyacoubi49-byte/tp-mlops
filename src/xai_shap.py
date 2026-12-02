import matplotlib
matplotlib.use('Agg')
import shap
import matplotlib.pyplot as plt
from xai_commun import m, Xte, CAS

explainer = shap.TreeExplainer(m)
shap_values = explainer(Xte)

print("SHAP values shape:", shap_values.values.shape)

cas_explanation = explainer(CAS)[0, :, 1]

shap.plots.waterfall(cas_explanation, show=False)
plt.tight_layout()
plt.savefig('reports/shap_mme_benali.png', dpi=120, bbox_inches='tight')
plt.close()

fraud_explanation = shap_values[:, :, 1]

shap.plots.beeswarm(fraud_explanation, show=False)
plt.tight_layout()
plt.savefig('reports/shap_global.png', dpi=120, bbox_inches='tight')
plt.close()

print("Graphiques SHAP sauvegardes.")
