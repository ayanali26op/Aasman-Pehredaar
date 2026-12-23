# Aasman Pehredaar — HyperLocal Shield

**Local Weather Signals. Earlier Action.** SIH26077 · Ministry of Earth Sciences problem statement · Disaster Management

A responsive weather dashboard and FastAPI backend for Purnia, Nawada, and other searchable locations. It uses Open-Meteo forecast data, a Leaflet/OpenStreetMap location map, a six-hour view, and transparent screening rules for selected severe-weather signals.

## What is included

- A dark, responsive dashboard with current model conditions, a six-hour forecast chart, location search, map, and generated estimate alerts.
- FastAPI endpoints for health, current conditions, forecast, location search, risk, and alerts.
- A modular rule-based risk engine. Each result includes its parameters, short explanation, and a data-confidence note.
- An empty ML integration contract in `backend/models/ml_pipeline.py`. There is no trained model or invented training data.

## Run on Windows

Open PowerShell in this project folder. Python 3.10 or newer is recommended.

If Python is not installed, install Python 3.12 from [python.org](https://www.python.org/downloads/windows/) first, and select **Add python.exe to PATH** in the installer. Close and reopen PowerShell after installation.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
python -m uvicorn backend.main:app --reload
```

Then open <http://127.0.0.1:8000>. If PowerShell blocks venv activation, run the server using `\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload` without activating it. The backend API docs are at <http://127.0.0.1:8000/docs>.

Quick checks:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
Invoke-RestMethod 'http://127.0.0.1:8000/api/weather?latitude=25.78&longitude=87.47'
Invoke-RestMethod 'http://127.0.0.1:8000/api/forecast?latitude=25.78&longitude=87.47'
Invoke-RestMethod 'http://127.0.0.1:8000/api/risk?latitude=25.78&longitude=87.47'
Invoke-RestMethod 'http://127.0.0.1:8000/api/location/search?q=Nawada'
```

## Data and interpretation

- Forecast data comes from Open-Meteo's public forecast and geocoding APIs. No API key is needed. Requests use `Asia/Kolkata`; responses are cached in memory for five minutes.
- “Current conditions” are the provider's current model conditions, not a neighbourhood sensor observation.
- The risk screen uses forecast precipitation, precipitation probability, CAPE (when available), and wind gusts. It is a prototype heuristic, not an official warning, calibrated probability, or verified AI prediction. The rule assumptions are visible in `backend/services/risk_engine.py`.
- Lightning potential is indirect (instability and precipitation); there is no lightning detection feed. Flash-flood screening does not include terrain, drainage, rivers, or soil saturation. Data gaps remain unscored.
- Map shading is a simple location-centered estimate marker, not radar imagery, a forecast hazard footprint, or an official warning polygon. Map tiles are from CARTO using OpenStreetMap data.
- For real safety decisions, check the [India Meteorological Department](https://mausam.imd.gov.in/) and local authorities.

## Architecture

```text
backend/main.py                  FastAPI app and frontend serving
backend/routes/                  API endpoint definitions
backend/services/weather_service.py  Open-Meteo client, caching, response shaping
backend/services/risk_engine.py      Explainable rule-based estimate
backend/services/alert_service.py    App-generated estimate notices
backend/models/ml_pipeline.py        Future model extension points
frontend/index.html               Dashboard structure
frontend/css/style.css            Visual system and responsive layout
frontend/js/app.js                API wiring, charts, map, interactions
```

Third-party browser assets (Leaflet, Chart.js, and Google Fonts) load from CDNs, so the page needs internet access. The weather dashboard also needs outbound network access to Open-Meteo. With no connection, the frontend shows an error state rather than sample weather.

## Future improvements

Connect official warning feeds with clear source and issue-time attribution; validate thresholds with meteorologists and documented local impact data; add terrain, drainage, and river inputs; and evaluate any future ML model on real, licensed, out-of-sample data before presenting predictions.
