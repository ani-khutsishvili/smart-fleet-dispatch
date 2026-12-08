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
