from __future__ import annotations

from smart_fleet_dispatch.data.repositories import DriverRepository
from smart_fleet_dispatch.models import Driver


class DriverService:
    def __init__(self, repository: DriverRepository) -> None:
        self._repository = repository

    def create_driver(self, name: str, rating: float, status: str, x: float, y: float) -> int:
        self._validate(name, rating)
        return self._repository.add(Driver(name=name.strip(), rating=rating, status=status, current_x=x, current_y=y))

    def update_driver(self, driver_id: int, name: str, rating: float, status: str, x: float, y: float) -> None:
        self._validate(name, rating)
        self._repository.update(Driver(id=driver_id, name=name.strip(), rating=rating, status=status, current_x=x, current_y=y))

    def delete_driver(self, driver_id: int) -> None:
        self._repository.delete(driver_id)

    def list_drivers(self) -> list[Driver]:
        return self._repository.list_all()

    def set_status(self, driver_id: int, status: str) -> None:
        self._repository.set_status(driver_id, status)

    @staticmethod
    def _validate(name: str, rating: float) -> None:
        if not name.strip():
            raise ValueError("Driver name is required.")
        if not 0 <= rating <= 5:
            raise ValueError("Rating must be between 0 and 5.")

