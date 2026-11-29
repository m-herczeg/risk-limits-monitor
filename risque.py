import pandas as pd

HEURES = {"Dec-26": 744, "Q1-27": 2160, "Cal-27": 8760}


def statut(utilisation, seuil_orange):
    if pd.isna(utilisation):
        return "SANS LIMITE"
    elif utilisation > 1:
        return "ROUGE"
    elif utilisation >= seuil_orange:
        return "ORANGE"
    else:
        return "VERT"


def controle_positions(positions, limites, seuil_orange):
    tableau = positions.groupby("zone")["mw"].sum().to_frame("valeur")
    tableau["limite"] = pd.Series(limites)
    tableau["utilisation"] = tableau["valeur"].abs() / tableau["limite"]

    statuts = []
    for u in tableau["utilisation"]:
        statuts.append(statut(u, seuil_orange))
    tableau["statut"] = statuts

    tableau["controle"] = "Position nette (MW)"
    return tableau


def var_historique(positions, prix, niveau):
    prix_jour = prix.resample("D").mean()
    variations = prix_jour.rolling(30).mean().diff().dropna()

    mwh = positions["mw"] * positions["echeance"].map(HEURES)
    exposition = mwh.groupby(positions["zone"]).sum()

    pnl = (variations[exposition.index] * exposition).sum(axis=1)
    return -pnl.quantile(1 - niveau)