from __future__ import annotations

from smart_fleet_dispatch.data.repositories import AnalyticsRepository


class AnalyticsService:
    def __init__(self, repository: AnalyticsRepository) -> None:
        self._repository = repository

    def driver_leaderboard(self, limit: int = 20) -> list[dict]:
        return self._repository.driver_leaderboard(limit)

    def revenue(self, period: str = "daily") -> list[dict]:
        return self._repository.revenue_by_period(period)

    def utilization(self) -> list[dict]:
        return self._repository.utilization()

    def above_average_drivers(self) -> list[dict]:
        return self._repository.above_average_drivers()

    def ride_counts(self) -> list[dict]:
        return self._repository.ride_count_by_day()

