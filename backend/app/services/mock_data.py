"""
Mock Data Generator — produces realistic intelligence and traffic data
so the platform feels alive and fully functional without any external APIs.
"""
import random
import math
import uuid
from datetime import datetime, timedelta
from typing import List, Tuple

from app.models.intelligence import IntelligencePoint, IntelType, ThreatLevel
from app.models.traffic import CCTVCamera, TrafficSegment, PredictionResult, CongestionLevel

# ---------------------------------------------------------------------------
# Delhi NCR region bounding box for realistic coordinates
# ---------------------------------------------------------------------------
DELHI_CENTER = (28.6139, 77.2090)
DELHI_BOUNDS = {
    "lat_min": 28.40, "lat_max": 28.85,
    "lng_min": 76.85, "lng_max": 77.45,
}

ZONE_NAMES = [
    "Connaught Place", "Karol Bagh", "Chandni Chowk", "Lajpat Nagar",
    "Saket", "Dwarka", "Rohini", "Pitampura", "Janakpuri", "Nehru Place",
    "Greater Kailash", "Hauz Khas", "Vasant Kunj", "Defence Colony",
    "Rajouri Garden", "Patel Nagar", "Model Town", "Civil Lines",
    "ITO", "Pragati Maidan", "India Gate", "Red Fort Zone",
    "Lodhi Road", "RK Puram", "Dhaula Kuan", "AIIMS Junction",
    "Moolchand", "Ashram Chowk", "Nizamuddin", "Sarai Kale Khan",
]

ROAD_NAMES = [
    "Ring Road", "Outer Ring Road", "Mathura Road", "GT Karnal Road",
    "NH-48 Expressway", "Vikas Marg", "Aurobindo Marg", "Lala Lajpat Rai Marg",
    "Bahadur Shah Zafar Marg", "Sardar Patel Marg", "Shanti Path",
    "Raj Path (Kartavya Path)", "Ashoka Road", "Janpath", "Barakhamba Road",
    "Kasturba Gandhi Marg", "Panchsheel Marg", "Africa Avenue",
    "Nelson Mandela Marg", "MG Road", "NH-24", "Noida Expressway",
]

INTEL_TITLES = {
    IntelType.OSINT: [
        "Social Media Chatter — Unusual Activity",
        "Forum Post — Infrastructure Vulnerability Discussion",
        "Public Dataset Anomaly Detected",
        "Open-Source Satellite Image — New Construction",
        "News Wire — Unscheduled Movement Report",
        "Dark Web Mention — High Priority Keyword",
        "Public Records Analysis — Entity Flagged",
        "Geolocation from Open Photo EXIF",
    ],
    IntelType.HUMINT: [
        "Field Agent Report — Direct Observation",
        "Confidential Source Debrief",
        "Surveillance Log — Person of Interest",
        "Embassy Cable — Diplomatic Movement",
        "Informant Tip — Supply Chain Irregularity",
        "Community Liaison Report",
        "Border Checkpoint Interview Summary",
    ],
    IntelType.IMINT: [
        "Satellite Overpass — Object Detection",
        "Aerial Reconnaissance — Vehicle Cluster",
        "Drone Footage Analysis — Perimeter Breach",
        "Thermal Imaging Sweep — Heat Signature",
        "High-Res Optical — Camp Layout Changed",
        "SAR Radar Pass — Ground Disturbance",
    ],
}

ANOMALY_TYPES = [
    "Stalled Heavy Vehicle", "Minor Fender Bender", "Road Construction",
    "Water Logging", "Signal Malfunction", "Overturned Truck",
    "VIP Movement", "Protest / Rally", "Accident — Multiple Vehicles",
]

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _rand_coord() -> Tuple[float, float]:
    lat = random.uniform(DELHI_BOUNDS["lat_min"], DELHI_BOUNDS["lat_max"])
    lng = random.uniform(DELHI_BOUNDS["lng_min"], DELHI_BOUNDS["lng_max"])
    return round(lat, 6), round(lng, 6)


def _rand_nearby(lat: float, lng: float, radius_km: float = 2.0) -> Tuple[float, float]:
    angle = random.uniform(0, 2 * math.pi)
    dist = random.uniform(0, radius_km) / 111.0  # rough deg conversion
    return round(lat + dist * math.cos(angle), 6), round(lng + dist * math.sin(angle), 6)


# ---------------------------------------------------------------------------
# Intelligence mock data
# ---------------------------------------------------------------------------

# Placeholder thumbnail URLs (small coloured squares — works without external deps)
_PLACEHOLDER_IMAGES = [
    "https://placehold.co/400x300/0a1628/00e5ff?text=SAT+IMAGE",
    "https://placehold.co/400x300/0a1628/ff6b6b?text=THERMAL",
    "https://placehold.co/400x300/0a1628/ffbe0b?text=DRONE+FEED",
    "https://placehold.co/400x300/0a1628/51cf66?text=RECON+PHOTO",
    "https://placehold.co/400x300/0a1628/845ef7?text=SIGINT+MAP",
    "https://placehold.co/400x300/0a1628/ff922b?text=OSINT+GRAB",
]


def generate_intelligence_points(count: int = 35) -> List[IntelligencePoint]:
    """Generate a set of realistic-looking intelligence data points."""
    points: List[IntelligencePoint] = []
    for i in range(count):
        itype = random.choice(list(IntelType))
        lat, lng = _rand_coord()
        threat = random.choices(
            list(ThreatLevel),
            weights=[40, 30, 20, 10],
            k=1,
        )[0]
        title = random.choice(INTEL_TITLES[itype])
        ts = datetime.utcnow() - timedelta(
            hours=random.randint(0, 72),
            minutes=random.randint(0, 59),
        )
        points.append(IntelligencePoint(
            id=str(uuid.uuid4()),
            intel_type=itype,
            title=title,
            description=f"Auto-generated intelligence entry #{i+1}. "
                        f"Sourced via {itype.value} pipeline. Analyst review pending.",
            latitude=lat,
            longitude=lng,
            threat_level=threat,
            source=random.choice(["AWS-S3-Bucket", "MongoDB-Cluster", "Manual-Upload", "API-Feed"]),
            timestamp=ts.isoformat(),
            image_url=random.choice(_PLACEHOLDER_IMAGES) if itype == IntelType.IMINT or random.random() > 0.5 else None,
            metadata={
                "classification": random.choice(["UNCLASSIFIED", "RESTRICTED", "CONFIDENTIAL"]),
                "analyst_id": f"ANL-{random.randint(100,999)}",
                "confidence": round(random.uniform(0.4, 1.0), 2),
            },
            verified=random.random() > 0.6,
        ))
    return points


# ---------------------------------------------------------------------------
# Traffic mock data
# ---------------------------------------------------------------------------

def generate_cctv_cameras(count: int = 20) -> List[CCTVCamera]:
    cameras: List[CCTVCamera] = []
    used_zones = random.sample(ZONE_NAMES, min(count, len(ZONE_NAMES)))
    for i in range(count):
        lat, lng = _rand_coord()
        zone = used_zones[i] if i < len(used_zones) else f"Zone-{i}"
        has_anomaly = random.random() < 0.25
        cameras.append(CCTVCamera(
            id=str(uuid.uuid4()),
            name=f"CAM-{zone.upper().replace(' ', '-')}",
            latitude=lat,
            longitude=lng,
            status=random.choices(["ONLINE", "OFFLINE"], weights=[90, 10], k=1)[0],
            vehicle_count=random.randint(5, 120),
            flow_rate=round(random.uniform(2.0, 45.0), 1),
            anomaly_detected=has_anomaly,
            anomaly_type=random.choice(ANOMALY_TYPES) if has_anomaly else None,
        ))
    return cameras


def generate_traffic_segments(count: int = 18) -> List[TrafficSegment]:
    segments: List[TrafficSegment] = []
    used_roads = random.sample(ROAD_NAMES, min(count, len(ROAD_NAMES)))
    for i in range(count):
        lat, lng = _rand_coord()
        end_lat, end_lng = _rand_nearby(lat, lng, 3.0)
        free_speed = random.uniform(40, 80)
        ratio = random.uniform(0.15, 1.0)
        cur_speed = round(free_speed * ratio, 1)
        if ratio > 0.8:
            level = CongestionLevel.FREE_FLOW
        elif ratio > 0.6:
            level = CongestionLevel.LIGHT
        elif ratio > 0.4:
            level = CongestionLevel.MODERATE
        elif ratio > 0.2:
            level = CongestionLevel.HEAVY
        else:
            level = CongestionLevel.STANDSTILL

        segments.append(TrafficSegment(
            id=str(uuid.uuid4()),
            name=used_roads[i] if i < len(used_roads) else f"Segment-{i}",
            start_lat=lat,
            start_lng=lng,
            end_lat=end_lat,
            end_lng=end_lng,
            current_speed_kmh=cur_speed,
            free_flow_speed_kmh=round(free_speed, 1),
            congestion_level=level,
            google_maps_speed=round(cur_speed + random.uniform(-5, 5), 1),
            cctv_vehicle_density=round(random.uniform(10, 95), 1),
            fusion_confidence=round(random.uniform(0.55, 0.99), 2),
        ))
    return segments


def generate_predictions(cameras: List[CCTVCamera], count: int = 12) -> List[PredictionResult]:
    """Generate LSTM-style congestion predictions for zones around cameras."""
    predictions: List[PredictionResult] = []
    selected = random.sample(cameras, min(count, len(cameras)))
    for cam in selected:
        cur = random.choice(list(CongestionLevel))
        # Simulate worsening trend
        p15 = min(cur.value + random.choice([0, 0, 1]), 5)
        p30 = min(p15 + random.choice([0, 0, 1, 1]), 5)
        p45 = min(p30 + random.choice([0, 1]), 5)

        factors = []
        if cam.anomaly_detected:
            factors.append(f"CCTV Anomaly: {cam.anomaly_type}")
        if random.random() > 0.5:
            factors.append("Historical peak-hour pattern")
        if random.random() > 0.6:
            factors.append("Google Maps speed drop detected")
        if random.random() > 0.7:
            factors.append("Inbound flow exceeds outbound capacity")

        predictions.append(PredictionResult(
            zone_name=cam.name.replace("CAM-", "").replace("-", " ").title(),
            latitude=cam.latitude,
            longitude=cam.longitude,
            current_level=CongestionLevel(cur),
            predicted_level_15min=CongestionLevel(p15),
            predicted_level_30min=CongestionLevel(p30),
            predicted_level_45min=CongestionLevel(p45),
            probability_standstill=round(random.uniform(5, 95), 1) if p45 >= 4 else round(random.uniform(0, 30), 1),
            contributing_factors=factors if factors else ["Normal traffic pattern"],
        ))
    return predictions
