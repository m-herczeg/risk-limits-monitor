import logging
import os
from datetime import date

import pandas as pd
import yaml
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

from risque import controle_positions, var_historique, statut

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

# 1. Charger les données
with open("limites.yaml", encoding="utf-8") as fichier:
    config = yaml.safe_load(fichier)

positions = pd.read_csv("positions.csv")
prix = pd.read_csv("prix_nordiques.csv", index_col="time_utc", parse_dates=True)

# 2. Les contrôles
tableau_positions = controle_positions(positions, config["limites_position_mw"], config["seuil_orange"])

var_95 = var_historique(positions, prix, 0.95)
limite_var = config["limite_var_95_eur"]
ligne_var = pd.DataFrame({
    "valeur": [round(var_95)],
    "limite": [limite_var],
    "utilisation": [var_95 / limite_var],
    "statut": [statut(var_95 / limite_var, config["seuil_orange"])],
    "controle": ["VaR 95 % 1 jour (EUR)"],
}, index=["BOOK"])

# 3. Le rapport
rapport = pd.concat([tableau_positions, ligne_var])
rapport.index.name = "perimetre"
rapport = rapport[["controle", "valeur", "limite", "utilisation", "statut"]]
print(rapport.round(2))

nom_fichier = f"rapport_{date.today()}.csv"
rapport.to_csv(nom_fichier)
logging.info(f"Rapport enregistré dans {nom_fichier}")

# 4. Les alertes
for perimetre, ligne in rapport.iterrows():
    if ligne["statut"] in ["ROUGE", "SANS LIMITE"]:
        logging.error(f"{perimetre} - {ligne['controle']} : {ligne['statut']}")
    elif ligne["statut"] == "ORANGE":
        logging.warning(f"{perimetre} - {ligne['controle']} : {ligne['utilisation']:.0%} de la limite")

# 5. Résumé des alertes, affiché sur la page de l'exécution GitHub
nb_alertes_graves = rapport["statut"].isin(["ROUGE", "SANS LIMITE"]).sum()

if nb_alertes_graves > 0:
    logging.error(f"{nb_alertes_graves} alerte(s) grave(s) : intervention requise")
else:
    logging.info("Aucune alerte grave")

resume = os.environ.get("GITHUB_STEP_SUMMARY")
if resume:
    with open(resume, "a", encoding="utf-8") as fichier:
        fichier.write(f"## Rapport de risque du {date.today()}\n\n")
        fichier.write(f"**Alertes graves : {nb_alertes_graves}**\n\n")
        fichier.write(rapport.round(2).to_html())