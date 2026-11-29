import pandas as pd
import yaml


def statut(utilisation, seuil_orange):
    if pd.isna(utilisation):
        return "SANS LIMITE"
    elif utilisation > 1:
        return "ROUGE"
    elif utilisation >= seuil_orange:
        return "ORANGE"
    else:
        return "VERT"


positions = pd.read_csv("positions.csv")

with open("limites.yaml", encoding="utf-8") as fichier:
    config = yaml.safe_load(fichier)

exposition = positions.groupby("zone")["mw"].sum().to_frame("position_nette")
exposition["limite"] = pd.Series(config["limites_position_mw"])
exposition["utilisation"] = exposition["position_nette"].abs() / exposition["limite"]

statuts = []
for u in exposition["utilisation"]:
    statuts.append(statut(u, config["seuil_orange"]))
exposition["statut"] = statuts

print(exposition.round(2))