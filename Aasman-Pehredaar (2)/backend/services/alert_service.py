from datetime import datetime
from zoneinfo import ZoneInfo

def build_alerts(forecast: dict, assessment: dict):
    alerts = []
    for risk in assessment.get("risks", []):
        if risk["level"] in ("HIGH", "SEVERE"):
            alerts.append({"location": f"{forecast.get('latitude')}, {forecast.get('longitude')}", "event": risk["name"], "level": risk["level"], "issued_at": datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(), "window": assessment["window"], "explanation": "; ".join(risk["reasons"]), "precaution": "Check official IMD and local authority updates. Move indoors during storms; avoid flooded roads and exposed areas.", "source": "Application-generated estimate from Open-Meteo forecast; not an official government alert."})
    return {"alerts": alerts, "source": "Application-generated estimates only", "official_warnings_integrated": False}
