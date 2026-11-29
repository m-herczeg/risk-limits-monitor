import pandas as pd

HEURES = {"Dec-26": 744, "Q1-27": 2160, "Cal-27": 8760}

# 1. Les scénarios de variation de prix
prix = pd.read_csv("prix_nordiques.csv", index_col="time_utc", parse_dates=True)
prix_jour = prix.resample("D").mean()
prix_terme = prix_jour.rolling(30).mean()
variations = prix_terme.diff().dropna()

print(f"Nombre de scénarios historiques : {len(variations)}")

# 2. L'exposition de chaque zone en MWh
positions = pd.read_csv("positions.csv")
positions["mwh"] = positions["mw"] * positions["echeance"].map(HEURES)
exposition = positions.groupby("zone")["mwh"].sum()

print("Exposition par zone (MWh) :")
print(exposition)

# 3. Le P&L du book dans chaque scénario
pnl_scenarios = (variations[exposition.index] * exposition).sum(axis=1)

# 4. La VaR
var_95 = -pnl_scenarios.quantile(0.05)
var_99 = -pnl_scenarios.quantile(0.01)

print(f"VaR 95 % à 1 jour : {var_95:,.0f} EUR")
print(f"VaR 99 % à 1 jour : {var_99:,.0f} EUR")

# 5. VaR de chaque zone prise seule
var_zones = {}
for zone in exposition.index:
    pnl_zone = variations[zone] * exposition[zone]
    var_zones[zone] = -pnl_zone.quantile(0.05)

var_zones = pd.Series(var_zones)
print("VaR 95 % par zone prise seule (EUR) :")
print(var_zones.round(0))

somme_var = var_zones.sum()
print(f"Somme des VaR par zone : {somme_var:,.0f} EUR")
print(f"VaR du book : {var_95:,.0f} EUR")
print(f"Bénéfice de diversification : {somme_var - var_95:,.0f} EUR")