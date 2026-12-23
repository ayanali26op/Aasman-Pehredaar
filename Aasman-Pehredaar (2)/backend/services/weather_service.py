"""Small async Open-Meteo client with short in-memory caching."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from time import monotonic
import httpx

BASE = "https://api.open-meteo.com/v1/forecast"
GEO = "https://geocoding-api.open-meteo.com/v1/search"
_cache: dict[str, tuple[float, dict]] = {}
TTL_SECONDS = 300

async def _fetch(url: str, params: dict, cache_key: str):
    cached = _cache.get(cache_key)
    if cached and monotonic() - cached[0] < TTL_SECONDS:
        return cached[1]
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()
    # Keep long-running demos bounded when users search many locations.
    if len(_cache) >= 200:
        expired = [key for key, (saved_at, _) in _cache.items() if monotonic() - saved_at >= TTL_SECONDS]
        for key in expired:
            _cache.pop(key, None)
        if len(_cache) >= 200:
            _cache.pop(next(iter(_cache)))
    _cache[cache_key] = (monotonic(), data)
    return data

def _params(lat, lon):
    return {"latitude": lat, "longitude": lon, "timezone": "Asia/Kolkata", "forecast_days": 2,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,rain,showers,weather_code,cloud_cover,wind_speed_10m,wind_gusts_10m",
            "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,precipitation,rain,showers,wind_speed_10m,wind_gusts_10m,weather_code,cape"}

async def get_weather(lat: float, lon: float):
    data = await _fetch(BASE, _params(lat, lon), f"weather:{lat:.4f}:{lon:.4f}")
    return {"source": "Open-Meteo forecast (current model conditions; not a local sensor)", "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "latitude": data.get("latitude"), "longitude": data.get("longitude"), "timezone": data.get("timezone"), "current": data.get("current", {}), "units": data.get("current_units", {})}

async def get_forecast(lat: float, lon: float):
    data = await _fetch(BASE, _params(lat, lon), f"weather:{lat:.4f}:{lon:.4f}")
    hourly = data.get("hourly", {})
    rows = []
    times = hourly.get("time", [])
    kolkata = ZoneInfo("Asia/Kolkata")
    now = datetime.now(kolkata).replace(minute=0, second=0, microsecond=0)
    start = 0
    found_future = False
    for idx, time in enumerate(times):
        try:
            forecast_time = datetime.fromisoformat(time)
            if forecast_time.tzinfo is None:
                forecast_time = forecast_time.replace(tzinfo=kolkata)
            if forecast_time >= now:
                start = idx
                found_future = True
                break
        except (TypeError, ValueError):
            continue
    if not found_future:
        start = len(times)
    for index in range(start, len(times)):
        if len(rows) == 6: break
        time = times[index]
        row = {"time": time}
        for key in ("temperature_2m", "precipitation_probability", "precipitation", "rain", "showers", "wind_speed_10m", "wind_gusts_10m", "weather_code", "cape"):
            values = hourly.get(key)
            row[key] = values[index] if values and index < len(values) else None
        rows.append(row)
    return {"source": "Open-Meteo numerical weather forecast", "retrieved_at": datetime.now(timezone.utc).isoformat(), "latitude": data.get("latitude"), "longitude": data.get("longitude"), "timezone": data.get("timezone"), "hourly": rows, "hourly_units": data.get("hourly_units", {})}

async def search_locations(query: str):
    data = await _fetch(GEO, {"name": query, "count": 8, "language": "en", "format": "json", "countryCode": "IN"}, f"geo:IN:{query.lower()}")
    return {"results": [{"name": x.get("name"), "admin1": x.get("admin1"), "country": x.get("country"), "latitude": x.get("latitude"), "longitude": x.get("longitude")} for x in data.get("results", [])]}
