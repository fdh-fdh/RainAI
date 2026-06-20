from datetime import datetime, timezone

import httpx

from .config import get_settings
from .data import load_demo_weather


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
DAILY_FIELDS = (
    "precipitation_sum",
    "precipitation_probability_max",
    "temperature_2m_max",
    "temperature_2m_min",
    "et0_fao_evapotranspiration",
)


async def fetch_weather_forecast(
    latitude: float,
    longitude: float,
    forecast_days: int,
) -> dict:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": ",".join(DAILY_FIELDS),
        "forecast_days": forecast_days,
        "timezone": "auto",
    }
    async with httpx.AsyncClient(timeout=get_settings().weather_timeout_seconds) as client:
        response = await client.get(OPEN_METEO_URL, params=params)
        response.raise_for_status()
        return response.json()


def normalize_weather(payload: dict) -> list[dict]:
    daily = payload["daily"]
    count = len(daily["time"])
    return [
        {
            "date": daily["time"][index],
            "precipitation_mm": daily["precipitation_sum"][index] or 0,
            "precipitation_probability": daily["precipitation_probability_max"][index] or 0,
            "temperature_max_c": daily["temperature_2m_max"][index],
            "temperature_min_c": daily["temperature_2m_min"][index],
            "evapotranspiration_mm": daily["et0_fao_evapotranspiration"][index] or 0,
        }
        for index in range(count)
    ]


def apply_scenario_to_weather(days: list[dict], scenario) -> list[dict]:
    return [
        {
            **day,
            "precipitation_mm": day["precipitation_mm"] * scenario.rainfall_multiplier,
            "temperature_max_c": day["temperature_max_c"] + scenario.temperature_delta,
            "temperature_min_c": day["temperature_min_c"] + scenario.temperature_delta,
        }
        for day in days
    ]


def aggregate_weather(days: list[dict]) -> dict:
    return {
        "total_precipitation_mm": round(sum(day["precipitation_mm"] for day in days), 2),
        "total_evapotranspiration_mm": round(sum(day["evapotranspiration_mm"] for day in days), 2),
        "maximum_temperature_c": max(day["temperature_max_c"] for day in days),
        "average_temperature_c": round(
            sum(day["temperature_max_c"] for day in days) / len(days), 2
        ),
    }


async def get_weather_context(
    latitude: float,
    longitude: float,
    forecast_days: int,
    scenario,
) -> dict:
    try:
        payload = await fetch_weather_forecast(latitude, longitude, forecast_days)
        baseline = normalize_weather(payload)
        source = "open_meteo_live"
        using_fallback = False
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        payload = load_demo_weather()
        baseline = normalize_weather(payload)[:forecast_days]
        source = "demo_fixture"
        using_fallback = True

    adjusted = apply_scenario_to_weather(baseline, scenario)
    return {
        "source": source,
        "using_fallback": using_fallback,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "baseline": aggregate_weather(baseline),
        "scenario": aggregate_weather(adjusted),
        "days": adjusted,
    }
