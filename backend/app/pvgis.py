"""PVGIS client."""

import httpx
from fastapi import HTTPException

base_url = "https://re.jrc.ec.europa.eu/api/v5_3"
LOSS = 14  # systeem verlies in %, PVGIS standaard
HOURLY_YEAR = 2023


def get_pvgis(tool: str, lat: float, lon: float, kwp: float, **extra) -> dict:
    params = {"lat": lat, "lon": lon, "peakpower": kwp, "loss": LOSS, "outputformat": "json", **extra}
    try:
        r = httpx.get(f"{base_url}/{tool}", params=params, timeout=40)
    except httpx.HTTPError:
        raise HTTPException(502, "PVGIS is not reachable right now")
    if r.status_code == 400:
        message = r.json().get("message", "PVGIS has no data for this location")
        raise HTTPException(422, f"No solar data for this location: {message}")
    if r.status_code != 200:
        raise HTTPException(502, f"PVGIS answered with status {r.status_code}")
    return r.json()["outputs"]


def monthly(lat: float, lon: float, kwp: float) -> tuple[float, list[float]]:
    """verwachte maandelijkse en jaarlijkse productie"""
    out = get_pvgis("PVcalc", lat, lon, kwp)

    yearly_kwh = out["totals"]["fixed"]["E_y"]

    month_rows = out["monthly"]["fixed"]
    monthly_kwh = [m["E_m"] for m in month_rows]

    return yearly_kwh, monthly_kwh


def hourly(lat: float, lon: float, kwp: float) -> list[tuple[int, int, float]]:
    """Returns: maand, uur, kWh voor elk uur van het jaar."""

    out = get_pvgis("seriescalc", lat, lon, kwp, pvcalculation=1, startyear=HOURLY_YEAR, endyear=HOURLY_YEAR)
    rows = out["hourly"]

    series = []
    for row in rows:
        time_text = row["time"]
        month = int(time_text[4:6])
        hour = int(time_text[9:11])

        power_watts = row["P"]
        kwh = power_watts / 1000

        series.append((month, hour, kwh))

    return series



