import httpx

base = "https://re.jrc.ec.europa.eu/api/v5_3"
p = dict(lat=51.9244, lon=4.4778, peakpower=5, loss=14, outputformat="json")



# pv = httpx.get(f"{base}/PVcalc", params=p, timeout=60).json()
# print(f'pv one month.......{pv["outputs"]["monthly"]["fixed"][0]}')
# # print(f'pv one month.......{pv["outputs"]["monthly"]["fixed"][0]}')   # one month: look at the field names
# print(f'pv one year...........{pv["outputs"]["totals"]["fixed"]}')       # yearly totals
#
# months = pv["outputs"]["monthly"]["fixed"]
#
# monthly_kwh = [{"month": m["month"], "kwh": m["E_m"]} for m in months]
# yearly_kwh = pv["outputs"]["totals"]["fixed"]["E_y"]
#
# for m in monthly_kwh:
#     print(m["month"], m["kwh"])
# print("year", yearly_kwh)

#
sc = httpx.get(f"{base}/seriescalc", params={**p, "pvcalculation": 1, "startyear": 2023, "endyear": 2023}, timeout=60).json()
# rows: for 2023, one row covers one hour, in P is in watts, one row ex:  {'time': '20231231:2311', 'P': 0.0, 'G(i)': 0.0, 'H_sun': 0.0, 'T2m': 8.01, 'WS10m': 8.62, 'Int': 0.0}
rows = sc["outputs"]["hourly"]
print(f'...rows...{len(rows)}')
print(f'battery.........{rows[12 + 24 * 180]}')         # row count, and one midday summer row 24*180, is 180 keer 24 uur, + 12 is midden op de dag 30 juni

annual_use = 3000
battery = 5

#productie in kWh, lijst met 8760 waardes, 24 voor elke dag v/h jaar, uit 2023
productie = [r["P"] / 1000 for r in rows]

# lijst met het verbruik per uur doorheen de dag, 's nachts weinig, iets meer in de ochtend, overdag weinig, piek in de avond
gewichten = [0.5]*6 + [0.8, 1.3, 1.2] + [0.8]*7 + [1.0, 1.4, 1.9, 2.0, 1.8, 1.4, 1.0, 0.7]
# alle uren in het jaar, puur alleen de gewichten van hoeveel verbruik
raw_gewichten= [gewichten[(int(r["time"][9:11]) + 1) % 24] for r in rows]

# print(f'...productie...{productie}')
# normaliseer rauwe gewichten zodat het gelijk is naar jaarlijks verbruik, 870 getallen, 24 voor elke dag van het haar
load = [w * annual_use / sum(raw_gewichten) for w in raw_gewichten]

# print(load)
# print(sum(load))

def eigen_verbruik(productie, load, capaciteit):
    stored = 0.0 # kWh nu in batterij
    used = 0.0 # zonne kWh die de klant zelf gebruikt

    for p, l in zip(productie, load):
        direct_gebruik = min(p, l) # solar die meteen gebruikt wordt
        used += direct_gebruik # direct verbruik gaat bij verbruik
        surplus = p - direct_gebruik # solar energie die over is
        deficit = l - direct_gebruik # energie die nodig is, maar er niet is door solar
        charge_batterij = min(surplus, capaciteit - stored) # wat in de batterij kan,
        stored += charge_batterij # hoe veel kWh is nu in de batterij
        discharge = min(deficit, stored) # wanneer solar niet geboeg is, geeft de batterij
        stored -= discharge # een hoeveelheid wordt van de batterij afgehaald
        used += discharge # de discharge wordt gebruikt en opgeteld bij de gebruikte energie

    # used: totale hoeveelheid zonne-energie gebruikt door klant
    return used

without = eigen_verbruik(productie, load, 0)
with_battery = eigen_verbruik(productie, load, battery)

print(f"production in kWh: {sum(productie)} , consumption {sum(load)} kWh")
print(f"self-used without battery: {without} kWh ({100 * without / sum(productie)}% of production)")
print(f"self-used with battery: {with_battery}")
print(f"battery adds: {with_battery - without}")



#
# r = httpx.get(f"{base}/PVcalc", params={**p, "lat": 54.0, "lon": 3.0})  # North Sea
# print(f' ............error, north sea:{r.status_code, r.json()}')                # what an error looks like