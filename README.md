# Multi-Source Fusion Platform

> **A unified geospatial intelligence & predictive traffic analytics platform**

This platform addresses two critical problem statements for multi-modal data fusion:

## Problem Statement 1 — Multi-Source Intelligence Fusion Dashboard

A centralized web-based dashboard that ingests and visualizes **OSINT**, **HUMINT**, and **IMINT** data from cloud databases, manual uploads, and satellite imagery on an interactive terrain map with hover-and-view instant previews.

### Key Features
- **Automated Data Ingestion** — MongoDB, AWS S3, JSON, CSV, and image upload support
- **Interactive Geospatial Map** — High-fidelity dark terrain map powered by Leaflet.js
- **Hover-and-View Pop-ups** — Instant IMINT image preview and metadata inspection
- **Threat Classification** — LOW / MEDIUM / HIGH / CRITICAL with visual indicators
- **Real-Time Intel Feed** — Live sidebar stream sorted by timestamp
- **Drag-and-Drop Upload** — JSON, CSV, and image file ingestion via drag-and-drop

## Problem Statement 4 — Predictive Traffic Congestion Modeling

A hybrid predictive traffic intelligence model that fuses **CCTV computer-vision analytics** with **Google Maps API data** to forecast standstill jams 15–45 minutes before they form.

### Key Features
- **YOLOv8 Vehicle Detection** — Real-time vehicle density and anomaly detection from CCTV feeds
- **Google Maps API Integration** — Regional traffic baseline from Traffic Layer data
- **Cross-Modal Fusion Algorithm** — Validates GPS congestion alerts against CCTV visual counts
- **LSTM Temporal Forecasting** — Predicts congestion evolution at +15, +30, +45 minute intervals
- **Interactive Heatmap Overlay** — Visualizes congestion density across the city grid
- **Prediction Timeline** — Visual progression of congestion levels with standstill probability

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | Python 3.10+, FastAPI, Uvicorn | Async API server, ML inference, data processing |
| **Frontend** | HTML5, CSS3, JavaScript (ES6+) | Interactive UI with glassmorphism design |
| **Mapping** | Leaflet.js, CARTO Dark Tiles | Geospatial visualization and heatmaps |
| **AI/ML** | YOLOv8 (simulated), LSTM heuristic | Vehicle detection, congestion forecasting |
| **Data** | In-memory stores, mock generators | Realistic simulated data for demonstration |

---

## Project Structure

```
Project/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── config.py            # Configuration and paths
│   │   ├── models/
│   │   │   ├── intelligence.py  # Pydantic models for PS-1
│   │   │   └── traffic.py       # Pydantic models for PS-4
│   │   ├── services/
│   │   │   ├── mock_data.py     # Realistic data generators
│   │   │   ├── data_ingestion.py    # CSV/JSON/image ingestion
│   │   │   └── traffic_prediction.py # Fusion & LSTM prediction
│   │   └── routers/
│   │       ├── intelligence.py  # API routes for PS-1
│   │       └── traffic.py       # API routes for PS-4
│   ├── requirements.txt
│   └── run.py                   # Server launch script
├── frontend/
│   ├── index.html               # Landing page
│   ├── dashboard.html           # Intelligence Dashboard (PS-1)
│   ├── traffic.html             # Traffic Prediction (PS-4)
│   ├── css/
│   │   └── styles.css           # Design system
│   └── js/
│       ├── dashboard.js         # Intelligence dashboard logic
│       └── traffic.js           # Traffic dashboard logic
├── data/
│   ├── uploads/                 # User-uploaded files
│   ├── mock_intelligence/       # Mock intel data
│   └── mock_traffic/            # Mock traffic data
└── README.md
```

---

## Quick Start

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Installation

```bash
# 1. Clone the repository
git clone <repository-url>
cd Project

# 2. Install Python dependencies
pip install -r backend/requirements.txt

# 3. Start the server
cd backend
python run.py
```

### Access the Platform

Open your browser and navigate to:

| Page | URL |
|------|-----|
| **Landing Page** | [http://localhost:8000](http://localhost:8000) |
| **Intelligence Dashboard** | [http://localhost:8000/dashboard](http://localhost:8000/dashboard) |
| **Traffic Prediction** | [http://localhost:8000/traffic](http://localhost:8000/traffic) |
| **API Documentation** | [http://localhost:8000/docs](http://localhost:8000/docs) |

---

## API Endpoints

### Intelligence Dashboard (PS-1)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/intelligence/points` | Get all intelligence data points |
| `GET` | `/api/intelligence/stats` | Get dashboard statistics |
| `POST` | `/api/intelligence/upload/json` | Upload JSON intelligence file |
| `POST` | `/api/intelligence/upload/csv` | Upload CSV intelligence file |
| `POST` | `/api/intelligence/upload/image` | Upload IMINT image |
| `POST` | `/api/intelligence/reset` | Reset with fresh mock data |

### Traffic Prediction (PS-4)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/traffic/cameras` | Get all CCTV camera nodes |
| `GET` | `/api/traffic/cameras/{id}/yolo` | Run YOLOv8 detection on camera |
| `GET` | `/api/traffic/segments` | Get monitored road segments |
| `GET` | `/api/traffic/predictions` | Get congestion predictions |
| `GET` | `/api/traffic/fusion/{id}` | Run cross-modal fusion |
| `POST` | `/api/traffic/predict/{id}` | Run temporal forecasting |
| `GET` | `/api/traffic/stats` | Get traffic dashboard stats |
| `POST` | `/api/traffic/refresh` | Refresh all traffic data |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Leaflet.js + Vanilla JS)       │
│  ┌──────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │ Landing Page  │  │ Intel Dashboard  │  │ Traffic Dashboard │  │
│  └──────────────┘  └──────────────────┘  └──────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │ REST API
┌────────────────────────────┴────────────────────────────────────┐
│                      BACKEND (FastAPI + Uvicorn)                │
│  ┌─────────────────┐  ┌──────────────────┐  ┌───────────────┐  │
│  │ Data Ingestion   │  │ Fusion Algorithm │  │ YOLO Detector │  │
│  │ (CSV/JSON/Image) │  │ (Cross-Modal)    │  │ (Simulated)   │  │
│  └─────────────────┘  └──────────────────┘  └───────────────┘  │
│  ┌─────────────────┐  ┌──────────────────┐                     │
│  │ Mock Data Gen    │  │ LSTM Forecaster  │                     │
│  │ (Delhi NCR)      │  │ (Heuristic)      │                     │
│  └─────────────────┘  └──────────────────┘                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## License

This project was built as a technical assessment submission.
