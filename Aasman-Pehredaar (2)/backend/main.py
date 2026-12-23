"""FastAPI entry point for Aasman Pehredaar."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from backend.routes import weather, locations

app = FastAPI(title="Aasman Pehredaar API", version="1.0.0", description="Weather forecasts and explainable rule-based risk estimates.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"])
app.include_router(weather.router, prefix="/api")
app.include_router(locations.router, prefix="/api")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "aasman-pehredaar", "risk_method": "explainable_rules"}

# Serve the frontend from the same origin when launched from the project root.
FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
if FRONTEND.exists():
    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
