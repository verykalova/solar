"""zelf model gemaakt voor het eigen gebruik. zie README voor aannames"""

DEFAULT_ANNUAL_USE_KWH = 3000.0

# Relative load by local clock hour: low at night, morning bump, evening peak.
weights = [0.5] * 6 + [0.8, 1.3, 1.2] + [0.8] * 7 + [1.0, 1.4, 1.9, 2.0, 1.8, 1.4, 1.0, 0.7]


def consumption_profile(series: list[tuple[int, int, float]], annual_kwh: float) -> list[float]:
    """ hour + 1, want lokale nederlandse tijd is UTC+1. Op basis van ingevoerde kWh in de frontend wordt de berekening gemaakt"""
    raw = [weights[(hour + 1) % 24] for _, hour, _ in series]
    scale = annual_kwh / sum(raw)
    return [w * scale for w in raw]


def simulate(pv: list[float], load: list[float], capacity_kwh: float) -> dict:
    stored = 0.0
    # self_used = exported = imported = 0.0
    self_used = 0.0
    for p, l in zip(pv, load):
        direct = min(p, l)
        surplus = p - direct
        deficit = l - direct
        self_used += direct

        charge = min(surplus, capacity_kwh - stored)  # only what fits
        stored += charge

        discharge = min(deficit, stored)  # only what the battery holds
        stored -= discharge
        self_used += discharge


    return {
        "selfUsedKwh": round(self_used, 1)
    }

def compare(series: list[tuple[int, int, float]], capacity_kwh: float, annual_kwh: float) -> dict:
    pv = [p for _, _, p in series]
    load = consumption_profile(series, annual_kwh)
    without = simulate(pv, load, 0.0)
    with_b = simulate(pv, load, capacity_kwh)
    return {
        "productionKwh": round(sum(pv), 1),
        "consumptionKwh": round(sum(load), 1),
        "withoutBattery": without,
        "withBattery": with_b,
        "batteryAddsKwh": round(with_b["selfUsedKwh"] - without["selfUsedKwh"], 1),
    }
