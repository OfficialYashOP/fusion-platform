"""
Main FastAPI Application — Multi-Source Intelligence & Traffic Prediction Platform.

This serves as the unified backend for:
  • Problem Statement 1: Multi-Source Intelligence Fusion Dashboard
  • Problem Statement 4: Multi-Source Fusion for Predictive Traffic Congestion Modeling
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.config import CORS_ORIGINS, FRONTEND_DIR, UPLOAD_DIR
from app.routers import intelligence, traffic

# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Multi-Source Fusion Intelligence & Traffic Platform",
    description=(
        "A unified platform that fuses OSINT/HUMINT/IMINT data onto an interactive "
        "geospatial dashboard (PS-1) and combines CCTV computer-vision analytics with "
        "Google Maps API data for predictive traffic congestion modeling (PS-4)."
    ),
    version="1.0.0",
)

# CORS — allow the frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(intelligence.router)
app.include_router(traffic.router)

# ---------------------------------------------------------------------------
# Static file serving
# ---------------------------------------------------------------------------
# Serve uploaded images
if os.path.isdir(UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Serve frontend static assets (css, js, assets folders)
if os.path.isdir(FRONTEND_DIR):
    for subdir in ("css", "js", "assets"):
        full = os.path.join(FRONTEND_DIR, subdir)
        if os.path.isdir(full):
            app.mount(f"/{subdir}", StaticFiles(directory=full), name=subdir)

# ---------------------------------------------------------------------------
# Frontend page routes
# ---------------------------------------------------------------------------

@app.get("/", include_in_schema=False)
async def serve_landing():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/dashboard", include_in_schema=False)
async def serve_dashboard():
    return FileResponse(os.path.join(FRONTEND_DIR, "dashboard.html"))


@app.get("/traffic", include_in_schema=False)
async def serve_traffic():
    return FileResponse(os.path.join(FRONTEND_DIR, "traffic.html"))


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/api/health")
async def health():
    return {
        "status": "operational",
        "platform": "Multi-Source Fusion Platform v1.0",
        "modules": {
            "intelligence_dashboard": "active",
            "traffic_prediction": "active",
        },
    }
