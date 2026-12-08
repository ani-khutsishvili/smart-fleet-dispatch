![CI](https://github.com/ani-khutsishvili/smart-fleet-dispatch/actions/workflows/ci.yml/badge.svg)
# Smart Fleet Dispatch & Analytics Platform

Desktop dispatcher dashboard for managing drivers, passengers, ride requests, ride assignment, maps, analytics, and driver performance rankings.

## Run

```bash
cd work
python -m pip install -r smart_fleet_dispatch/requirements.txt
python -m smart_fleet_dispatch.main
```

The first run creates `work/smart_fleet.sqlite3` and seeds realistic demo data:

- 100 drivers
- 1000 passengers
- 5000 completed rides
- 25 pending ride requests

## Architecture

```text
smart_fleet_dispatch/
    presentation/
        windows/
        widgets/
    business/
        services/
        algorithms/
    data/
        repositories/
        database/
    models/
    utils/
```

The UI uses services only. Services coordinate business workflows. Repositories own all SQL. Models are entity dataclasses. The ride matching algorithm is isolated in `business/algorithms/matching.py` and consumed through `RideMatchingService`.

## Moving Road-Based Map

The map page animates driver markers. It requests road-following route geometry from the public OSRM routing service and moves each driver along that returned road polyline toward a pending pickup. If internet access is unavailable during a demo, the map still shows animated fallback routes as dashed lines so the page remains usable.

# Smart Fleet Dispatch & Analytics Platform

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite3-003B57?logo=sqlite&logoColor=white)
![Leaflet](https://img.shields.io/badge/Map-Leaflet%20%2B%20OSRM-199900?logo=leaflet&logoColor=white)

A real-time desktop fleet dispatch simulator and analytics platform built with **Python**, **PyQt6**, and **SQLite**. Dispatchers can manage drivers and passengers, rank optimal drivers for incoming ride requests, monitor live KPIs, and visualize animated vehicle movement along real road networks.

## Interface Preview

### Dispatcher Dashboard
![Dispatcher Dashboard](screenshots/dashboard.png)

### Live Road-Based Fleet Map
![Fleet Map](screenshots/map.png)

### Fleet Analytics & Driver Leaderboard
![Fleet Analytics](screenshots/analytics.png)

## Key Features
- **Algorithmic Driver Matching:** Scores and ranks available drivers for pending ride requests based on proximity, active workload, and driver rating (`business/algorithms/matching.py`).
- **Live Road-Routing Simulation:** Integrates Leaflet/OpenStreetMap with the public OSRM routing API to animate drivers along real road polylines (with automatic dashed-line fallback when offline).
- **Operational Analytics:** Tracks daily revenue trends, ride volume, driver utilization, and top-performing driver leaderboards.
- **Layered Architecture:** Strictly separates UI (`presentation`), business workflows (`business`), SQL persistence (`data`), and domain entities (`models`).

## Quickstart

```bash
# 1. Clone the repository
git clone [https://github.com/ani-khutsishvili/smart-fleet-dispatch.git](https://github.com/ani-khutsishvili/smart-fleet-dispatch.git)
cd smart-fleet-dispatch

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 3. Install dependencies and launch the desktop app
pip install -r smart_fleet_dispatch/requirements.txt
python -m smart_fleet_dispatch.main