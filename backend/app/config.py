"""
Configuration for the Multi-Source Intelligence & Traffic Prediction Platform.
"""
import os

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "data")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
MOCK_INTEL_DIR = os.path.join(DATA_DIR, "mock_intelligence")
MOCK_TRAFFIC_DIR = os.path.join(DATA_DIR, "mock_traffic")
FRONTEND_DIR = os.path.join(PROJECT_DIR, "frontend")

# Ensure directories exist
for d in [UPLOAD_DIR, MOCK_INTEL_DIR, MOCK_TRAFFIC_DIR]:
    os.makedirs(d, exist_ok=True)

# Server config
HOST = "127.0.0.1"
PORT = 8000
CORS_ORIGINS = ["*"]
