"""
API Router — Traffic Congestion Prediction (Problem Statement 4).
"""
from fastapi import APIRouter
from typing import List, Dict

from app.models.traffic import (
    CCTVCamera, TrafficSegment, PredictionResult,
    TrafficDashboardStats, CongestionLevel,
)
from app.services.mock_data import (
    generate_cctv_cameras, generate_traffic_segments, generate_predictions,
)
from app.services.traffic_prediction import (
    fuse_traffic_data, predict_congestion, simulate_yolo_detection,
)

router = APIRouter(prefix="/api/traffic", tags=["Traffic Prediction"])

# In-memory stores
_cameras: List[CCTVCamera] = []
_segments: List[TrafficSegment] = []
_predictions: List[PredictionResult] = []
_initialized = False


def _ensure_init():
    global _cameras, _segments, _predictions, _initialized
    if not _initialized:
        _cameras = generate_cctv_cameras(20)
        _segments = generate_traffic_segments(18)
        _predictions = generate_predictions(_cameras, 12)
        _initialized = True


# ------------------------------------------------------------------
# CCTV Cameras
# ------------------------------------------------------------------

@router.get("/cameras", response_model=List[CCTVCamera])
async def get_cameras():
    """Get all CCTV camera nodes."""
    _ensure_init()
    return _cameras


@router.get("/cameras/{camera_id}/yolo", response_model=Dict)
async def get_yolo_detection(camera_id: str):
    """Run simulated YOLOv8 detection on a specific camera feed."""
    _ensure_init()
    for cam in _cameras:
        if cam.id == camera_id:
            return simulate_yolo_detection(cam)
    return {"error": "Camera not found"}


# ------------------------------------------------------------------
# Traffic Segments
# ------------------------------------------------------------------

@router.get("/segments", response_model=List[TrafficSegment])
async def get_segments():
    """Get all monitored road segments with traffic data."""
    _ensure_init()
    return _segments


# ------------------------------------------------------------------
# Fusion & Predictions
# ------------------------------------------------------------------

@router.get("/predictions", response_model=List[PredictionResult])
async def get_predictions():
    """Get all current congestion predictions."""
    _ensure_init()
    return _predictions


@router.get("/fusion/{segment_id}", response_model=Dict)
async def get_fusion_result(segment_id: str):
    """Run cross-modal fusion for a specific traffic segment."""
    _ensure_init()
    seg = None
    for s in _segments:
        if s.id == segment_id:
            seg = s
            break
    if not seg:
        return {"error": "Segment not found"}

    # Find cameras near this segment (simplified: within rough bbox)
    nearby = [
        c for c in _cameras
        if abs(c.latitude - seg.start_lat) < 0.05
        and abs(c.longitude - seg.start_lng) < 0.05
    ]
    result = fuse_traffic_data(seg, nearby)
    # Convert enum to value for JSON serialization
    result["validated_level"] = result["validated_level"].value
    return result


@router.post("/predict/{camera_id}", response_model=Dict)
async def run_prediction(camera_id: str):
    """Run the temporal forecasting model for a camera zone."""
    _ensure_init()
    cam = None
    for c in _cameras:
        if c.id == camera_id:
            cam = c
            break
    if not cam:
        return {"error": "Camera not found"}

    # Run the prediction engine
    inflow = cam.flow_rate
    outflow = inflow * 0.7 if cam.anomaly_detected else inflow * 0.95
    current = CongestionLevel.HEAVY if cam.vehicle_count > 60 else CongestionLevel.MODERATE

    l15, l30, l45, prob = predict_congestion(
        current_level=current,
        inflow_rate=inflow,
        outflow_rate=outflow,
        anomaly=cam.anomaly_detected,
    )

    return {
        "camera_id": cam.id,
        "camera_name": cam.name,
        "current_vehicles": cam.vehicle_count,
        "current_level": current.value,
        "predicted_15min": l15.value,
        "predicted_30min": l30.value,
        "predicted_45min": l45.value,
        "probability_standstill": prob,
        "anomaly": cam.anomaly_type if cam.anomaly_detected else None,
    }


# ------------------------------------------------------------------
# Stats
# ------------------------------------------------------------------

@router.get("/stats", response_model=TrafficDashboardStats)
async def get_stats():
    """Get aggregated traffic dashboard statistics."""
    _ensure_init()
    online = [c for c in _cameras if c.status == "ONLINE"]
    congested = [s for s in _segments if s.congestion_level.value >= 3]
    anomalies = [c for c in _cameras if c.anomaly_detected]
    avg_speed = sum(s.current_speed_kmh for s in _segments) / max(len(_segments), 1)
    return TrafficDashboardStats(
        total_cameras=len(_cameras),
        cameras_online=len(online),
        total_segments=len(_segments),
        segments_congested=len(congested),
        active_anomalies=len(anomalies),
        avg_city_speed_kmh=round(avg_speed, 1),
        predictions_generated=len(_predictions),
    )


@router.post("/refresh")
async def refresh_data():
    """Refresh all traffic data with new simulated values."""
    global _initialized
    _initialized = False
    _ensure_init()
    return {"success": True, "message": "Traffic data refreshed."}
