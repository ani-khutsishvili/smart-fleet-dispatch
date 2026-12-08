from __future__ import annotations

from smart_fleet_dispatch.data.repositories import PassengerRepository, RideRepository
from smart_fleet_dispatch.models import Passenger


class PassengerService:
    def __init__(self, passenger_repository: PassengerRepository, ride_repository: RideRepository) -> None:
        self._passenger_repository = passenger_repository
        self._ride_repository = ride_repository

    def create_passenger(self, name: str, phone: str) -> int:
        if not name.strip() or not phone.strip():
            raise ValueError("Passenger name and phone are required.")
        return self._passenger_repository.add(Passenger(name=name.strip(), phone=phone.strip()))

    def update_passenger(self, passenger_id: int, name: str, phone: str) -> None:
        self._passenger_repository.update(Passenger(id=passenger_id, name=name.strip(), phone=phone.strip()))

    def delete_passenger(self, passenger_id: int) -> None:
        self._passenger_repository.delete(passenger_id)

    def list_passengers(self, limit: int = 250) -> list[Passenger]:
        return self._passenger_repository.list_all(limit)

    def history(self, passenger_id: int) -> list[dict]:
        return self._ride_repository.history_for_passenger(passenger_id)

