import pandas as pd

from risque import statut, controle_positions, var_historique

SEUIL = 0.8


# --- Tests de la fonction statut ---

def test_statut_vert():
    assert statut(0.5, SEUIL) == "VERT"


def test_statut_orange():
    assert statut(0.9, SEUIL) == "ORANGE"


def test_statut_rouge():
    assert statut(1.17, SEUIL) == "ROUGE"


def test_statut_sans_limite():
    assert statut(float("nan"), SEUIL) == "SANS LIMITE"


def test_statut_exactement_a_la_limite():
    assert statut(1.0, SEUIL) == "ORANGE"


# --- Tests du contrôle des positions ---

def test_position_vendeuse_comptee_en_valeur_absolue():
    positions = pd.DataFrame([{"zone": "SE_4", "echeance": "Q1-27", "mw": -35}])
    tableau = controle_positions(positions, {"SE_4": 30}, SEUIL)
    assert tableau.loc["SE_4", "statut"] == "ROUGE"


def test_zone_sans_limite_jamais_verte():
    positions = pd.DataFrame([{"zone": "NO_1", "echeance": "Q1-27", "mw": 60}])
    tableau = controle_positions(positions, {"DK_1": 50}, SEUIL)
    assert tableau.loc["NO_1", "statut"] == "SANS LIMITE"


# --- Tests de la VaR ---

PRIX = pd.read_csv("prix_nordiques.csv", index_col="time_utc", parse_dates=True)


def test_var_positions_qui_se_compensent():
    positions = pd.DataFrame([
        {"zone": "DK_1", "echeance": "Q1-27", "mw": 10},
        {"zone": "DK_1", "echeance": "Q1-27", "mw": -10},
    ])
    assert var_historique(positions, PRIX, 0.95) == 0


def test_var_double_quand_la_position_double():
    simple = pd.DataFrame([{"zone": "DK_1", "echeance": "Q1-27", "mw": 10}])
    double = pd.DataFrame([{"zone": "DK_1", "echeance": "Q1-27", "mw": 20}])
    var_simple = var_historique(simple, PRIX, 0.95)
    var_double = var_historique(double, PRIX, 0.95)
    assert abs(var_double - 2 * var_simple) < 0.01