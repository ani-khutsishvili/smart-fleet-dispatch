from __future__ import annotations

import random
from datetime import datetime, timedelta

try:
    from faker import Faker
except ModuleNotFoundError:  # pragma: no cover - only used before dependencies are installed.
    Faker = None

from smart_fleet_dispatch.data.database import DatabaseManager


class _FallbackFaker:
    first_names = ["Nino", "Giorgi", "Mariam", "Luka", "Tamar", "Davit", "Ana", "Sandro"]
    last_names = ["Beridze", "Kapanadze", "Kiknadze", "Japaridze", "Lomidze", "Abashidze"]

    def __init__(self) -> None:
        self.unique = self
        self._phone_counter = 555_000_000

    def name(self) -> str:
        return f"{random.choice(self.first_names)} {random.choice(self.last_names)}"

    def phone_number(self) -> str:
        self._phone_counter += 1
        return f"+995 {self._phone_counter}"


class DemoDataSeeder:
    """Creates realistic development data for analytics-heavy screens."""

    def __init__(self, database: DatabaseManager, seed: int = 42) -> None:
        self._database = database
        random.seed(seed)
        if Faker is None:
            self._faker = _FallbackFaker()
        else:
            self._faker = Faker()
            Faker.seed(seed)

    def seed_if_empty(self, drivers: int = 100, passengers: int = 1000, rides: int = 5000) -> None:
        with self._database.connect() as connection:
            existing = connection.execute("SELECT COUNT(*) AS count FROM drivers").fetchone()["count"]
        if existing:
            return
        self.seed(drivers, passengers, rides)

    def seed(self, driver_count: int = 100, passenger_count: int = 1000, ride_count: int = 5000) -> None:
        with self._database.transaction() as connection:
            driver_ids = []
            for _ in range(driver_count):
                cursor = connection.execute(
                    "INSERT INTO drivers (name, rating, status, current_x, current_y) VALUES (?, ?, ?, ?, ?)",
                    (
                        self._faker.name(),
                        round(random.uniform(3.4, 5.0), 2),
                        random.choice(["available", "available", "busy", "offline"]),
                        round(random.uniform(41.62, 41.82), 6),
                        round(random.uniform(44.65, 44.92), 6),
                    ),
                )
                driver_ids.append(cursor.lastrowid)

            passenger_ids = []
            for _ in range(passenger_count):
                cursor = connection.execute(
                    "INSERT INTO passengers (name, phone) VALUES (?, ?)",
                    (self._faker.name(), self._faker.unique.phone_number()[:32]),
                )
                passenger_ids.append(cursor.lastrowid)

            for _ in range(ride_count):
                passenger_id = random.choice(passenger_ids)
                driver_id = random.choice(driver_ids)
                start_time = datetime.now() - timedelta(days=random.randint(0, 90), minutes=random.randint(0, 1440))
                duration = timedelta(minutes=random.randint(8, 55))
                end_time = start_time + duration
                pickup_x = round(random.uniform(41.62, 41.82), 6)
                pickup_y = round(random.uniform(44.65, 44.92), 6)
                destination_x = round(random.uniform(41.62, 41.82), 6)
                destination_y = round(random.uniform(44.65, 44.92), 6)
                distance = round(((pickup_x - destination_x) ** 2 + (pickup_y - destination_y) ** 2) ** 0.5 * 100, 2)
                price = round(4.5 + distance * 2.35, 2)
                request_cursor = connection.execute(
                    """
                    INSERT INTO ride_requests
                        (passenger_id, pickup_x, pickup_y, destination_x, destination_y, request_time, status)
                    VALUES (?, ?, ?, ?, ?, ?, 'assigned')
                    """,
                    (passenger_id, pickup_x, pickup_y, destination_x, destination_y, start_time.isoformat(timespec="seconds")),
                )
                connection.execute(
                    """
                    INSERT INTO rides
                        (driver_id, passenger_id, request_id, start_time, end_time, distance, price, rating, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'completed')
                    """,
                    (
                        driver_id,
                        passenger_id,
                        request_cursor.lastrowid,
                        start_time.isoformat(timespec="seconds"),
                        end_time.isoformat(timespec="seconds"),
                        distance,
                        price,
                        round(random.uniform(3.0, 5.0), 1),
                    ),
                )

            for _ in range(25):
                passenger_id = random.choice(passenger_ids)
                connection.execute(
                    """
                    INSERT INTO ride_requests
                        (passenger_id, pickup_x, pickup_y, destination_x, destination_y, request_time, status)
                    VALUES (?, ?, ?, ?, ?, ?, 'pending')
                    """,
                    (
                        passenger_id,
                        round(random.uniform(41.62, 41.82), 6),
                        round(random.uniform(44.65, 44.92), 6),
                        round(random.uniform(41.62, 41.82), 6),
                        round(random.uniform(44.65, 44.92), 6),
                        datetime.now().isoformat(timespec="seconds"),
                    ),
                )
