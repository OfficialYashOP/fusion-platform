"""
Traffic Prediction Service — implements the fusion algorithm and
a simplified LSTM-inspired temporal forecasting model.

In a production system this would use a trained LSTM/GNN.
Here we implement a deterministic heuristic model that mirrors LSTM
behaviour for demonstration purposes.
"""
import math
import random
from typing import List, Dict, Tuple
from datetime import datetime

from app.models.traffic import (
    CCTVCamera, TrafficSegment, PredictionResult, CongestionLevel,
)


# ---------------------------------------------------------------------------
# Fusion Algorithm — Cross-Modal Correlation
# ---------------------------------------------------------------------------

def fuse_traffic_data(
    segment: TrafficSegment,
    nearby_cameras: List[CCTVCamera],
) -> Dict:
    """
    Validate Google Maps congestion data against CCTV visual counts.
    Returns a fusion result with confidence score and validated level.
    """
    if not nearby_cameras:
        return {
            "validated_level": segment.congestion_level,
            "fusion_confidence": 0.3,
            "source": "google_maps_only",
            "discrepancy": False,
        }

    # Average CCTV density
    avg_density = sum(c.vehicle_count for c in nearby_cameras) / len(nearby_cameras)
    any_anomaly = any(c.anomaly_detected for c in nearby_cameras)

    # Map density to expected congestion level
    if avg_density > 90:
        cctv_level = CongestionLevel.STANDSTILL
    elif avg_density > 65:
        cctv_level = CongestionLevel.HEAVY
    elif avg_density > 40:
        cctv_level = CongestionLevel.MODERATE
    elif avg_density > 20:
        cctv_level = CongestionLevel.LIGHT
    else:
        cctv_level = CongestionLevel.FREE_FLOW

    gps_level = segment.congestion_level
    discrepancy = abs(gps_level.value - cctv_level.value) >= 2

    # Fusion: trust CCTV more when there is a discrepancy and an anomaly
    if discrepancy and any_anomaly:
        validated = cctv_level
        confidence = 0.92
    elif discrepancy:
        # Average of both sources
        avg_val = round((gps_level.value + cctv_level.value) / 2)
        validated = CongestionLevel(min(max(avg_val, 1), 5))
        confidence = 0.70
    else:
        validated = gps_level
        confidence = 0.95

    return {
        "validated_level": validated,
        "fusion_confidence": round(confidence, 2),
        "source": "cross_modal_fusion",
        "discrepancy": discrepancy,
        "gps_level": gps_level.value,
        "cctv_level": cctv_level.value,
        "anomaly_present": any_anomaly,
    }


# ---------------------------------------------------------------------------
# Temporal Forecasting (LSTM-inspired heuristic)
# ---------------------------------------------------------------------------

def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def predict_congestion(
    current_level: CongestionLevel,
    inflow_rate: float,
    outflow_rate: float,
    anomaly: bool = False,
    hour_of_day: int | None = None,
) -> Tuple[CongestionLevel, CongestionLevel, CongestionLevel, float]:
    """
    Predict congestion levels at +15, +30, +45 minutes using a
    deterministic heuristic model inspired by LSTM gating.

    Returns: (level_15, level_30, level_45, prob_standstill)
    """
    if hour_of_day is None:
        hour_of_day = datetime.utcnow().hour

    # Peak hour multiplier (IST rush hours: 8-10 AM, 5-8 PM)
    ist_hour = (hour_of_day + 5) % 24  # rough UTC -> IST
    if 8 <= ist_hour <= 10 or 17 <= ist_hour <= 20:
        peak_factor = 1.4
    else:
        peak_factor = 1.0

    # Net pressure: positive means congestion is building
    pressure = (inflow_rate - outflow_rate) / max(outflow_rate, 1.0)
    if anomaly:
        pressure += 0.6  # blockage accelerates build-up

    pressure *= peak_factor

    # Project levels
    base = current_level.value
    l15 = min(max(round(base + pressure * 0.5), 1), 5)
    l30 = min(max(round(base + pressure * 1.0), 1), 5)
    l45 = min(max(round(base + pressure * 1.4), 1), 5)

    # Probability of standstill in the next 45 min
    prob = _sigmoid((pressure * 2.0) + (base - 3.0)) * 100.0

    return (
        CongestionLevel(l15),
        CongestionLevel(l30),
        CongestionLevel(l45),
        round(prob, 1),
    )


# ---------------------------------------------------------------------------
# YOLO Vehicle Detection Stub
# ---------------------------------------------------------------------------

def simulate_yolo_detection(camera: CCTVCamera) -> Dict:
    """
    Simulates a YOLOv8 object-detection pass on a CCTV frame.
    In production this would call an actual YOLO inference pipeline.
    """
    vehicle_count = camera.vehicle_count
    return {
        "camera_id": camera.id,
        "camera_name": camera.name,
        "frame_timestamp": datetime.utcnow().isoformat(),
        "detections": {
            "cars": max(0, vehicle_count - random.randint(0, 10)),
            "trucks": random.randint(0, max(1, vehicle_count // 10)),
            "buses": random.randint(0, max(1, vehicle_count // 15)),
            "two_wheelers": random.randint(0, max(1, vehicle_count // 5)),
            "auto_rickshaws": random.randint(0, max(1, vehicle_count // 8)),
        },
        "total_vehicles": vehicle_count,
        "density_percent": round(min(vehicle_count / 1.2, 100), 1),
        "anomaly_detected": camera.anomaly_detected,
        "anomaly_type": camera.anomaly_type,
        "model": "YOLOv8n (simulated)",
        "inference_ms": round(random.uniform(12, 45), 1),
    }
