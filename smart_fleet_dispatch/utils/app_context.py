from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from smart_fleet_dispatch.business.algorithms import RideMatchingAlgorithm
from smart_fleet_dispatch.business.services import (
    AnalyticsService,
    DriverService,
    PassengerService,
    RideMatchingService,
    RideService,
)
from smart_fleet_dispatch.data.database import DatabaseManager
from smart_fleet_dispatch.data.repositories import (
    AnalyticsRepository,
    DriverRepository,
    PassengerRepository,
    RideRepository,
    RideRequestRepository,
)


@dataclass(slots=True)
class AppContext:
    database: DatabaseManager
    driver_service: DriverService
    passenger_service: PassengerService
    ride_service: RideService
    matching_service: RideMatchingService
    analytics_service: AnalyticsService


class AppContextFactory:
    @staticmethod
    def create(database_path: Path) -> AppContext:
        database = DatabaseManager(database_path)
        database.initialize()

        driver_repository = DriverRepository(database)
        passenger_repository = PassengerRepository(database)
        request_repository = RideRequestRepository(database)
        ride_repository = RideRepository(database)
        analytics_repository = AnalyticsRepository(database)

        return AppContext(
            database=database,
            driver_service=DriverService(driver_repository),
            passenger_service=PassengerService(passenger_repository, ride_repository),
            ride_service=RideService(request_repository, ride_repository, driver_repository, passenger_repository),
            matching_service=RideMatchingService(
                driver_repository,
                ride_repository,
                request_repository,
                RideMatchingAlgorithm(),
            ),
            analytics_service=AnalyticsService(analytics_repository),
        )

