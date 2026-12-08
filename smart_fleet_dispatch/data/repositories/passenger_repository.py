from __future__ import annotations

from smart_fleet_dispatch.data.repositories.base import BaseRepository
from smart_fleet_dispatch.models import Passenger


class PassengerRepository(BaseRepository):
    def add(self, passenger: Passenger) -> int:
        with self._database.transaction() as connection:
            cursor = connection.execute(
                "INSERT INTO passengers (name, phone) VALUES (?, ?)",
                (passenger.name, passenger.phone),
            )
            return int(cursor.lastrowid)

    def update(self, passenger: Passenger) -> None:
        if passenger.id is None:
            raise ValueError("Cannot update a passenger without an id.")
        with self._database.transaction() as connection:
            connection.execute(
                "UPDATE passengers SET name = ?, phone = ? WHERE id = ?",
                (passenger.name, passenger.phone, passenger.id),
            )

    def delete(self, passenger_id: int) -> None:
        with self._database.transaction() as connection:
            connection.execute("DELETE FROM passengers WHERE id = ?", (passenger_id,))

    def list_all(self, limit: int = 250) -> list[Passenger]:
        with self._database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM passengers ORDER BY name LIMIT ?", (limit,)
            ).fetchall()
        return [Passenger(id=row["id"], name=row["name"], phone=row["phone"]) for row in rows]

    def get(self, passenger_id: int) -> Passenger | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT * FROM passengers WHERE id = ?", (passenger_id,)).fetchone()
        return Passenger(id=row["id"], name=row["name"], phone=row["phone"]) if row else None

