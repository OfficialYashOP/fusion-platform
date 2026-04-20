"""
Pydantic models for the Traffic Congestion Prediction system (Problem Statement 4).
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
import uuid
from datetime import datetime


class CongestionLevel(int, Enum):
    FREE_FLOW = 1
    LIGHT = 2
    MODERATE = 3
    HEAVY = 4
    STANDSTILL = 5


class CCTVCamera(BaseModel):
    """A CCTV camera node on the traffic network."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    latitude: float
    longitude: float
    status: str = "ONLINE"
    vehicle_count: int = 0
    flow_rate: float = 0.0  # vehicles per minute
    anomaly_detected: bool = False
    anomaly_type: Optional[str] = None
    last_updated: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class TrafficSegment(BaseModel):
    """A road segment with traffic data."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    start_lat: float
    start_lng: float
    end_lat: float
    end_lng: float
    current_speed_kmh: float = 40.0
    free_flow_speed_kmh: float = 60.0
    congestion_level: CongestionLevel = CongestionLevel.FREE_FLOW
    google_maps_speed: Optional[float] = None
    cctv_vehicle_density: Optional[float] = None
    fusion_confidence: float = 0.0  # 0 to 1
    last_updated: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class PredictionResult(BaseModel):
    """A congestion prediction for a specific zone."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    zone_name: str
    latitude: float
    longitude: float
    current_level: CongestionLevel
    predicted_level_15min: CongestionLevel
    predicted_level_30min: CongestionLevel
    predicted_level_45min: CongestionLevel
    probability_standstill: float = 0.0  # 0 to 100%
    contributing_factors: List[str] = []
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class TrafficDashboardStats(BaseModel):
    """Overall traffic dashboard statistics."""
    total_cameras: int = 0
    cameras_online: int = 0
    total_segments: int = 0
    segments_congested: int = 0
    active_anomalies: int = 0
    avg_city_speed_kmh: float = 0.0
    predictions_generated: int = 0
    last_updated: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
