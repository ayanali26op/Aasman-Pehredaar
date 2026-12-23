"""Transparent screening heuristics; not an official warning or verified AI model."""
from datetime import datetime
from zoneinfo import ZoneInfo

def _max(rows, key):
    values = [row.get(key) for row in rows if isinstance(row.get(key), (int, float))]
    return max(values) if values else None

def _risk(name, score, reasons, params, confidence):
    level = "LOW" if score < 25 else "MODERATE" if score < 50 else "HIGH" if score < 75 else "SEVERE"
    return {"name": name, "score": round(score), "level": level, "reasons": reasons, "parameters": params, "confidence": confidence}

def assess(forecast: dict):
    rows = forecast.get("hourly", [])
    rain = _max(rows, "precipitation")
    prob = _max(rows, "precipitation_probability")
    gust = _max(rows, "wind_gusts_10m")
    cape = _max(rows, "cape")
    # Open-Meteo precipitation is hourly mm; six-hour accumulation sums available values.
    total = sum(r.get("precipitation") or 0 for r in rows if isinstance(r.get("precipitation"), (int, float))) if rows else None
    available = sum(any(isinstance(r.get(k), (int, float)) for r in rows) for k in ("precipitation", "precipitation_probability", "wind_gusts_10m", "cape"))
    risks = []
    # Prototype screening assumptions (not calibrated thresholds): each mm/h
    # contributes 5 points to a 0-100 display score. Validation against local
    # impacts and meteorologist review is required before operational use.
    if rain is not None:
        risks.append(_risk("Heavy rainfall", min(100, rain * 5), [f"Peak forecast hourly precipitation: {rain:g} mm"], {"peak_hourly_precipitation_mm": rain, "six_hour_precipitation_mm": total, "precipitation_probability_percent": prob}, "medium" if prob is not None else "low"))
    # CAPE is a broad instability indicator, not a storm/lightning detector.
    if prob is not None and cape is not None:
        score = min(100, prob * 0.55 + min(cape / 15, 30))
        risks.append(_risk("Thunderstorm potential", score, [f"Forecast precipitation probability: {prob:g}%", f"Forecast CAPE: {cape:g} J/kg (instability indicator)"], {"precipitation_probability_percent": prob, "cape_j_kg": cape}, "medium"))
    elif prob is not None:
        risks.append(_risk("Thunderstorm potential", prob * 0.45, ["Precipitation probability is available; CAPE is missing, so instability is not assessed."], {"precipitation_probability_percent": prob, "cape_j_kg": None}, "low"))
    if prob is not None and cape is not None:
        risks.append(_risk("Lightning potential", min(100, prob * .45 + min(cape / 18, 25)), ["Instability and precipitation forecast are used as indirect indicators; this is not lightning detection."], {"precipitation_probability_percent": prob, "cape_j_kg": cape}, "low"))
    # Flood proxy adds forecast accumulation and peak intensity. It intentionally
    # cannot account for terrain, drainage, soil saturation, or river levels.
    if total is not None:
        risks.append(_risk("Flash flood potential", min(100, total * 4 + (rain or 0) * 2), [f"Forecast six-hour precipitation accumulation: {total:g} mm", "Terrain, drainage and river observations are not included."], {"six_hour_precipitation_mm": total, "peak_hourly_precipitation_mm": rain}, "low"))
    # Wind score begins increasing above 25 km/h and is not an impact forecast.
    if gust is not None:
        risks.append(_risk("High wind", max(0, min(100, (gust - 25) * 2.5)), [f"Peak forecast gust: {gust:g} km/h"], {"peak_gust_kmh": gust}, "medium"))
    overall = max((r["score"] for r in risks), default=0)
    return {"method": "Rule-based forecast screening; not AI and not an official warning", "overall_score": round(overall), "overall_level": "LOW" if overall < 25 else "MODERATE" if overall < 50 else "HIGH" if overall < 75 else "SEVERE", "data_availability": f"{available}/4 parameter groups available", "window": "Next 6 forecast hours", "risks": risks, "generated_at": datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()}
