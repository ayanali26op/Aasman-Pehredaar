from fastapi import APIRouter, HTTPException, Query
from backend.services.weather_service import search_locations

router = APIRouter()

@router.get("/location/search")
async def location_search(q: str = Query(..., min_length=2, max_length=80)):
    try:
        return await search_locations(q)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Location search is temporarily unavailable: {exc}")
