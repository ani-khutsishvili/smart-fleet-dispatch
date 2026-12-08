from __future__ import annotations

from datetime import datetime

from smart_fleet_dispatch.data.repositories.base import BaseRepository
from smart_fleet_dispatch.models import Ride


class RideRepository(BaseRepository):
    def add(self, ride: Ride) -> int:
        with self._database.transaction() as connection:
            cursor = connection.execute(
                """
                INSERT INTO rides
                    (driver_id, passenger_id, request_id, start_time, end_time, distance, price, rating, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ride.driver_id,
                    ride.passenger_id,
                    ride.request_id,
                    ride.start_time.isoformat(timespec="seconds"),
                    ride.end_time.isoformat(timespec="seconds") if ride.end_time else None,
                    ride.distance,
                    ride.price,
                    ride.rating,
                    ride.status,
                ),
            )
            return int(cursor.lastrowid)

    def active_for_driver_count(self, driver_id: int) -> int:
        with self._database.connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS count FROM rides WHERE driver_id = ? AND status = 'active'",
                (driver_id,),
            ).fetchone()
        return int(row["count"])

    def active_rides(self) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT r.id, d.name AS driver_name, p.name AS passenger_name,
                       r.start_time, r.distance, r.price, r.status
                FROM rides r
                JOIN drivers d ON d.id = r.driver_id
                JOIN passengers p ON p.id = r.passenger_id
                WHERE r.status = 'active'
                ORDER BY r.start_time DESC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def complete(self, ride_id: int, rating: float, end_time: datetime) -> None:
        with self._database.transaction() as connection:
            connection.execute(
                "UPDATE rides SET status = 'completed', rating = ?, end_time = ? WHERE id = ?",
                (rating, end_time.isoformat(timespec="seconds"), ride_id),
            )

    def history_for_passenger(self, passenger_id: int) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT r.id, d.name AS driver_name, p.name AS passenger_name,
                       rr.pickup_x, rr.pickup_y, rr.destination_x, rr.destination_y,
                       r.start_time, r.end_time, r.distance, r.price, r.rating, r.status
                FROM rides r
                JOIN drivers d ON d.id = r.driver_id
                JOIN passengers p ON p.id = r.passenger_id
                JOIN ride_requests rr ON rr.id = r.request_id
                WHERE p.id = ?
                ORDER BY r.start_time DESC
                LIMIT 100
                """,
                (passenger_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def dashboard_summary(self) -> dict:
        with self._database.connect() as connection:
            row = connection.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM rides WHERE status = 'active') AS active_rides,
                    (SELECT COUNT(*) FROM drivers WHERE status = 'available') AS available_drivers,
                    (SELECT COUNT(*) FROM ride_requests WHERE status = 'pending') AS pending_requests,
                    COALESCE((SELECT SUM(price) FROM rides WHERE status = 'completed'), 0) AS total_revenue
                """
            ).fetchone()
        return dict(row)

    def recent_completed(self, limit: int = 100) -> list[Ride]:
        with self._database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM rides WHERE status = 'completed' ORDER BY end_time DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._to_model(row) for row in rows]

    @staticmethod
    def _to_model(row) -> Ride:
        return Ride(
            id=row["id"],
            driver_id=row["driver_id"],
            passenger_id=row["passenger_id"],
            request_id=row["request_id"],
            start_time=datetime.fromisoformat(row["start_time"]),
            end_time=datetime.fromisoformat(row["end_time"]) if row["end_time"] else None,
            distance=row["distance"],
            price=row["price"],
            rating=row["rating"],
            status=row["status"],
        )

