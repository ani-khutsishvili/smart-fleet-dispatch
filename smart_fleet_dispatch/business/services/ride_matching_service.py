from __future__ import annotations

from smart_fleet_dispatch.business.algorithms import DriverCandidate, RideMatchingAlgorithm
from smart_fleet_dispatch.data.repositories import DriverRepository, RideRepository, RideRequestRepository


class RideMatchingService:
    def __init__(
        self,
        driver_repository: DriverRepository,
        ride_repository: RideRepository,
        request_repository: RideRequestRepository,
        algorithm: RideMatchingAlgorithm,
    ) -> None:
        self._driver_repository = driver_repository
        self._ride_repository = ride_repository
        self._request_repository = request_repository
        self._algorithm = algorithm

    def rank_drivers_for_request(self, request_id: int) -> list[DriverCandidate]:
        request = self._request_repository.get(request_id)
        if request is None:
            raise ValueError("Ride request not found.")
        drivers = self._driver_repository.available()
        active_counts = {
            driver.id: self._ride_repository.active_for_driver_count(driver.id)
            for driver in drivers
            if driver.id is not None
        }
        return self._algorithm.rank(request, drivers, active_counts)

    def best_driver_for_request(self, request_id: int) -> DriverCandidate | None:
        ranking = self.rank_drivers_for_request(request_id)
        return ranking[0] if ranking else None

