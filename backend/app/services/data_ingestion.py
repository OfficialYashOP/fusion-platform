"""
Data Ingestion Service — handles file uploads (CSV, JSON, images)
and converts them into IntelligencePoint objects.
"""
import json
import csv
import io
import uuid
import os
from datetime import datetime
from typing import List, Optional

from app.models.intelligence import IntelligencePoint, IntelType, ThreatLevel
from app.config import UPLOAD_DIR


async def ingest_json(content: bytes) -> List[IntelligencePoint]:
    """Parse a JSON file containing intelligence data points."""
    data = json.loads(content.decode("utf-8"))
    points = []

    if isinstance(data, dict):
        data = [data]

    for entry in data:
        point = IntelligencePoint(
            id=entry.get("id", str(uuid.uuid4())),
            intel_type=IntelType(entry.get("intel_type", "OSINT")),
            title=entry.get("title", "Untitled Report"),
            description=entry.get("description", "No description provided."),
            latitude=float(entry.get("latitude", 28.6139)),
            longitude=float(entry.get("longitude", 77.2090)),
            threat_level=ThreatLevel(entry.get("threat_level", "LOW")),
            source=entry.get("source", "JSON Upload"),
            timestamp=entry.get("timestamp", datetime.utcnow().isoformat()),
            image_url=entry.get("image_url"),
            metadata=entry.get("metadata", {}),
            verified=entry.get("verified", False),
        )
        points.append(point)
    return points


async def ingest_csv(content: bytes) -> List[IntelligencePoint]:
    """Parse a CSV file with columns: title, intel_type, latitude, longitude, threat_level, description."""
    text = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))
    points = []

    for row in reader:
        point = IntelligencePoint(
            id=str(uuid.uuid4()),
            intel_type=IntelType(row.get("intel_type", "OSINT").strip().upper()),
            title=row.get("title", "CSV Entry"),
            description=row.get("description", "Imported from CSV."),
            latitude=float(row.get("latitude", 28.6139)),
            longitude=float(row.get("longitude", 77.2090)),
            threat_level=ThreatLevel(row.get("threat_level", "LOW").strip().upper()),
            source="CSV Upload",
            timestamp=row.get("timestamp", datetime.utcnow().isoformat()),
            verified=False,
        )
        points.append(point)
    return points


async def save_uploaded_image(filename: str, content: bytes) -> str:
    """Save an uploaded image to the uploads directory, return a URL path."""
    safe_name = f"{uuid.uuid4().hex[:8]}_{filename}"
    filepath = os.path.join(UPLOAD_DIR, safe_name)
    with open(filepath, "wb") as f:
        f.write(content)
    return f"/uploads/{safe_name}"
