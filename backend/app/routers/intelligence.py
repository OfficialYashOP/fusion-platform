"""
API Router — Intelligence Fusion Dashboard (Problem Statement 1).
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List

from app.models.intelligence import IntelligencePoint, IntelUploadResponse, DashboardStats, IntelType
from app.services.mock_data import generate_intelligence_points
from app.services.data_ingestion import ingest_json, ingest_csv, save_uploaded_image

router = APIRouter(prefix="/api/intelligence", tags=["Intelligence Dashboard"])

# In-memory store (would be MongoDB in production)
_intel_store: List[IntelligencePoint] = []
_initialized = False


def _ensure_init():
    global _intel_store, _initialized
    if not _initialized:
        _intel_store = generate_intelligence_points(35)
        _initialized = True


# ------------------------------------------------------------------
# GET endpoints
# ------------------------------------------------------------------

@router.get("/points", response_model=List[IntelligencePoint])
async def get_all_points():
    """Retrieve all intelligence data points for map rendering."""
    _ensure_init()
    return _intel_store


@router.get("/points/{point_id}", response_model=IntelligencePoint)
async def get_point(point_id: str):
    """Retrieve a single intelligence point by ID."""
    _ensure_init()
    for p in _intel_store:
        if p.id == point_id:
            return p
    raise HTTPException(status_code=404, detail="Intelligence point not found")


@router.get("/stats", response_model=DashboardStats)
async def get_stats():
    """Get aggregated dashboard statistics."""
    _ensure_init()
    return DashboardStats(
        total_points=len(_intel_store),
        osint_count=sum(1 for p in _intel_store if p.intel_type == IntelType.OSINT),
        humint_count=sum(1 for p in _intel_store if p.intel_type == IntelType.HUMINT),
        imint_count=sum(1 for p in _intel_store if p.intel_type == IntelType.IMINT),
        critical_alerts=sum(1 for p in _intel_store if p.threat_level.value == "CRITICAL"),
    )


# ------------------------------------------------------------------
# POST endpoints — data ingestion
# ------------------------------------------------------------------

@router.post("/upload/json", response_model=IntelUploadResponse)
async def upload_json(file: UploadFile = File(...)):
    """Upload a JSON file containing intelligence entries."""
    _ensure_init()
    if not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="File must be .json")
    content = await file.read()
    try:
        new_points = await ingest_json(content)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse JSON: {e}")
    _intel_store.extend(new_points)
    return IntelUploadResponse(
        success=True,
        message=f"Successfully ingested {len(new_points)} intelligence points from JSON.",
        points_added=len(new_points),
        points=new_points,
    )


@router.post("/upload/csv", response_model=IntelUploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    """Upload a CSV file containing intelligence entries."""
    _ensure_init()
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be .csv")
    content = await file.read()
    try:
        new_points = await ingest_csv(content)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse CSV: {e}")
    _intel_store.extend(new_points)
    return IntelUploadResponse(
        success=True,
        message=f"Successfully ingested {len(new_points)} intelligence points from CSV.",
        points_added=len(new_points),
        points=new_points,
    )


@router.post("/upload/image", response_model=dict)
async def upload_image(
    file: UploadFile = File(...),
    latitude: float = 28.6139,
    longitude: float = 77.2090,
    title: str = "IMINT Upload",
):
    """Upload an image (JPEG/PNG) and create an IMINT intelligence point."""
    _ensure_init()
    allowed = (".jpg", ".jpeg", ".png", ".webp")
    if not any(file.filename.lower().endswith(ext) for ext in allowed):
        raise HTTPException(status_code=400, detail=f"Image must be one of {allowed}")

    content = await file.read()
    image_url = await save_uploaded_image(file.filename, content)

    point = IntelligencePoint(
        intel_type=IntelType.IMINT,
        title=title,
        description=f"Image uploaded: {file.filename}",
        latitude=latitude,
        longitude=longitude,
        source="Image Upload",
        image_url=image_url,
        verified=False,
    )
    _intel_store.append(point)

    return {
        "success": True,
        "message": "Image uploaded and IMINT point created.",
        "point": point.model_dump(),
        "image_url": image_url,
    }


@router.post("/reset")
async def reset_data():
    """Reset the intelligence store with fresh mock data."""
    global _intel_store, _initialized
    _initialized = False
    _ensure_init()
    return {"success": True, "message": "Data reset with fresh mock data.", "count": len(_intel_store)}
