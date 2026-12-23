from fastapi import APIRouter, HTTPException, Query
from backend.services.weather_service import get_weather, get_forecast
from backend.services.risk_engine import assess
from backend.services.alert_service import build_alerts

router = APIRouter()

def coords(latitude: float = Query(..., ge=-90, le=90), longitude: float = Query(..., ge=-180, le=180)):
    return latitude, longitude

@router.get("/weather")
async def weather(latitude: float = Query(..., ge=-90, le=90), longitude: float = Query(..., ge=-180, le=180)):
    try:
        return await get_weather(latitude, longitude)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Weather provider is temporarily unavailable: {exc}")

@router.get("/forecast")
async def forecast(latitude: float = Query(..., ge=-90, le=90), longitude: float = Query(..., ge=-180, le=180)):
    try:
        return await get_forecast(latitude, longitude)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Forecast provider is temporarily unavailable: {exc}")

@router.get("/risk")
async def risk(latitude: float = Query(..., ge=-90, le=90), longitude: float = Query(..., ge=-180, le=180)):
    try:
        forecast_data = await get_forecast(latitude, longitude)
        return assess(forecast_data)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not assess forecast risk: {exc}")

@router.get("/alerts")
async def alerts(latitude: float = Query(..., ge=-90, le=90), longitude: float = Query(..., ge=-180, le=180)):
    try:
        fc = await get_forecast(latitude, longitude)
        risk_data = assess(fc)
        return build_alerts(fc, risk_data)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not create estimate alerts: {exc}")
