"""
Pydantic models for the Intelligence Fusion Dashboard (Problem Statement 1).
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
import uuid
from datetime import datetime


class IntelType(str, Enum):
    OSINT = "OSINT"
    HUMINT = "HUMINT"
    IMINT = "IMINT"


class ThreatLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class IntelligencePoint(BaseModel):
    """A single intelligence data point on the map."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    intel_type: IntelType
    title: str
    description: str
    latitude: float
    longitude: float
    threat_level: ThreatLevel = ThreatLevel.LOW
    source: str = "Unknown"
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    image_url: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    verified: bool = False


class IntelUploadResponse(BaseModel):
    """Response after uploading intelligence data."""
    success: bool
    message: str
    points_added: int = 0
    points: List[IntelligencePoint] = []


class DashboardStats(BaseModel):
    """Overall dashboard statistics."""
    total_points: int = 0
    osint_count: int = 0
    humint_count: int = 0
    imint_count: int = 0
    critical_alerts: int = 0
    last_updated: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
