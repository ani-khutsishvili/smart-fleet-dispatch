from __future__ import annotations

from datetime import datetime

from smart_fleet_dispatch.data.repositories.base import BaseRepository
from smart_fleet_dispatch.models import RideRequest


class RideRequestRepository(BaseRepository):
    def add(self, request: RideRequest) -> int:
        with self._database.transaction() as connection:
            cursor = connection.execute(
                """
                INSERT INTO ride_requests
                    (passenger_id, pickup_x, pickup_y, destination_x, destination_y, request_time, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    request.passenger_id,
                    request.pickup_x,
                    request.pickup_y,
                    request.destination_x,
                    request.destination_y,
                    request.request_time.isoformat(timespec="seconds"),
                    request.status,
                ),
            )
            return int(cursor.lastrowid)

    def pending(self) -> list[RideRequest]:
        with self._database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM ride_requests WHERE status = 'pending' ORDER BY request_time"
            ).fetchall()
        return [self._to_model(row) for row in rows]

    def get(self, request_id: int) -> RideRequest | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT * FROM ride_requests WHERE id = ?", (request_id,)).fetchone()
        return self._to_model(row) if row else None

    def set_status(self, request_id: int, status: str) -> None:
        with self._database.transaction() as connection:
            connection.execute("UPDATE ride_requests SET status = ? WHERE id = ?", (status, request_id))

    @staticmethod
    def _to_model(row) -> RideRequest:
        return RideRequest(
            id=row["id"],
            passenger_id=row["passenger_id"],
            pickup_x=row["pickup_x"],
            pickup_y=row["pickup_y"],
            destination_x=row["destination_x"],
            destination_y=row["destination_y"],
            request_time=datetime.fromisoformat(row["request_time"]),
            status=row["status"],
        )

