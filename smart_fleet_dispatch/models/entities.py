from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class DriverStatus(StrEnum):
    AVAILABLE = "available"
    BUSY = "busy"
    OFFLINE = "offline"


class RideRequestStatus(StrEnum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    CANCELLED = "cancelled"


class RideStatus(StrEnum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass(slots=True)
class Driver:
    name: str
    rating: float
    status: str
    current_x: float
    current_y: float
    id: int | None = None


@dataclass(slots=True)
class Passenger:
    name: str
    phone: str
    id: int | None = None


@dataclass(slots=True)
class RideRequest:
    passenger_id: int
    pickup_x: float
    pickup_y: float
    destination_x: float
    destination_y: float
    request_time: datetime
    status: str
    id: int | None = None


@dataclass(slots=True)
class Ride:
    driver_id: int
    passenger_id: int
    request_id: int
    start_time: datetime
    end_time: datetime | None
    distance: float
    price: float
    rating: float | None
    status: str
    id: int | None = None

