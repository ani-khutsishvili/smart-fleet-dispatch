from __future__ import annotations

from smart_fleet_dispatch.data.repositories.base import BaseRepository
from smart_fleet_dispatch.models import Driver


class DriverRepository(BaseRepository):
    def add(self, driver: Driver) -> int:
        with self._database.transaction() as connection:
            cursor = connection.execute(
                """
                INSERT INTO drivers (name, rating, status, current_x, current_y)
                VALUES (?, ?, ?, ?, ?)
                """,
                (driver.name, driver.rating, driver.status, driver.current_x, driver.current_y),
            )
            return int(cursor.lastrowid)

    def update(self, driver: Driver) -> None:
        if driver.id is None:
            raise ValueError("Cannot update a driver without an id.")
        with self._database.transaction() as connection:
            connection.execute(
                """
                UPDATE drivers
                SET name = ?, rating = ?, status = ?, current_x = ?, current_y = ?
                WHERE id = ?
                """,
                (driver.name, driver.rating, driver.status, driver.current_x, driver.current_y, driver.id),
            )

    def delete(self, driver_id: int) -> None:
        with self._database.transaction() as connection:
            connection.execute("DELETE FROM drivers WHERE id = ?", (driver_id,))

    def get(self, driver_id: int) -> Driver | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT * FROM drivers WHERE id = ?", (driver_id,)).fetchone()
        return self._to_model(row) if row else None

    def list_all(self) -> list[Driver]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT * FROM drivers ORDER BY name").fetchall()
        return [self._to_model(row) for row in rows]

    def available(self) -> list[Driver]:
        with self._database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM drivers WHERE status = 'available' ORDER BY rating DESC"
            ).fetchall()
        return [self._to_model(row) for row in rows]

    def set_status(self, driver_id: int, status: str) -> None:
        with self._database.transaction() as connection:
            connection.execute("UPDATE drivers SET status = ? WHERE id = ?", (status, driver_id))

    @staticmethod
    def _to_model(row) -> Driver:
        return Driver(
            id=row["id"],
            name=row["name"],
            rating=row["rating"],
            status=row["status"],
            current_x=row["current_x"],
            current_y=row["current_y"],
        )

