from __future__ import annotations

import math
from datetime import datetime

from smart_fleet_dispatch.data.repositories import DriverRepository, PassengerRepository, RideRepository, RideRequestRepository
from smart_fleet_dispatch.models import Ride, RideRequest


class RideService:
    BASE_FARE = 4.5
    PRICE_PER_UNIT = 2.35

    def __init__(
        self,
        request_repository: RideRequestRepository,
        ride_repository: RideRepository,
        driver_repository: DriverRepository,
        passenger_repository: PassengerRepository,
    ) -> None:
        self._request_repository = request_repository
        self._ride_repository = ride_repository
        self._driver_repository = driver_repository
        self._passenger_repository = passenger_repository

    def create_request(self, passenger_id: int, pickup_x: float, pickup_y: float, destination_x: float, destination_y: float) -> int:
        if self._passenger_repository.get(passenger_id) is None:
            raise ValueError("Passenger does not exist.")
        request = RideRequest(
            passenger_id=passenger_id,
            pickup_x=pickup_x,
            pickup_y=pickup_y,
            destination_x=destination_x,
            destination_y=destination_y,
            request_time=datetime.now(),
            status="pending",
        )
        return self._request_repository.add(request)

    def pending_requests(self) -> list[RideRequest]:
        return self._request_repository.pending()

    def assign_driver(self, request_id: int, driver_id: int) -> int:
        request = self._request_repository.get(request_id)
        driver = self._driver_repository.get(driver_id)
        if request is None or driver is None:
            raise ValueError("Request or driver not found.")
        if request.status != "pending":
            raise ValueError("Only pending requests can be assigned.")
        distance = math.dist((request.pickup_x, request.pickup_y), (request.destination_x, request.destination_y))
        price = round(self.BASE_FARE + distance * self.PRICE_PER_UNIT, 2)
        ride = Ride(
            driver_id=driver_id,
            passenger_id=request.passenger_id,
            request_id=request_id,
            start_time=datetime.now(),
            end_time=None,
            distance=round(distance, 2),
            price=price,
            rating=None,
            status="active",
        )
        ride_id = self._ride_repository.add(ride)
        self._request_repository.set_status(request_id, "assigned")
        self._driver_repository.set_status(driver_id, "busy")
        return ride_id

    def complete_ride(self, ride_id: int, driver_id: int, rating: float) -> None:
        self._ride_repository.complete(ride_id, rating, datetime.now())
        self._driver_repository.set_status(driver_id, "available")

    def active_rides(self) -> list[dict]:
        return self._ride_repository.active_rides()

    def dashboard_summary(self) -> dict:
        return self._ride_repository.dashboard_summary()

