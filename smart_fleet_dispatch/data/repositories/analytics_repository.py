from __future__ import annotations

from smart_fleet_dispatch.data.repositories.base import BaseRepository


class AnalyticsRepository(BaseRepository):
    def driver_leaderboard(self, limit: int = 20) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    d.id,
                    d.name,
                    COALESCE(SUM(CASE WHEN r.status = 'completed' THEN r.price END), 0) AS revenue,
                    COUNT(CASE WHEN r.status = 'completed' THEN 1 END) AS completed_rides,
                    ROUND(AVG(CASE WHEN r.status = 'completed' THEN r.rating END), 2) AS average_rating,
                    RANK() OVER (
                        ORDER BY
                            COALESCE(SUM(CASE WHEN r.status = 'completed' THEN r.price END), 0) DESC,
                            COUNT(CASE WHEN r.status = 'completed' THEN 1 END) DESC,
                            COALESCE(AVG(CASE WHEN r.status = 'completed' THEN r.rating END), 0) DESC
                    ) AS driver_rank
                FROM drivers d
                LEFT JOIN rides r ON r.driver_id = d.id
                GROUP BY d.id, d.name
                ORDER BY driver_rank
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def revenue_by_period(self, period: str) -> list[dict]:
        expressions = {
            "daily": "date(end_time)",
            "weekly": "strftime('%Y-W%W', end_time)",
            "monthly": "strftime('%Y-%m', end_time)",
        }
        if period not in expressions:
            raise ValueError("period must be daily, weekly, or monthly")
        bucket_expr = expressions[period]
        with self._database.connect() as connection:
            rows = connection.execute(
                f"""
                SELECT {bucket_expr} AS bucket,
                       ROUND(SUM(price), 2) AS total_revenue,
                       ROUND(AVG(price), 2) AS average_fare,
                       COUNT(*) AS ride_count
                FROM rides
                WHERE status = 'completed' AND end_time IS NOT NULL
                GROUP BY bucket
                ORDER BY bucket DESC
                LIMIT 30
                """
            ).fetchall()
        return [dict(row) for row in reversed(rows)]

    def utilization(self) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT d.name,
                       COUNT(r.id) AS handled_rides,
                       ROUND(
                           100.0 * COUNT(r.id) / NULLIF((SELECT COUNT(*) FROM rides WHERE status = 'completed'), 0),
                           2
                       ) AS utilization_percent
                FROM drivers d
                LEFT JOIN rides r ON r.driver_id = d.id AND r.status = 'completed'
                GROUP BY d.id, d.name
                HAVING handled_rides > 0
                ORDER BY utilization_percent DESC
                LIMIT 20
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def above_average_drivers(self) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT d.id, d.name, ROUND(AVG(r.rating), 2) AS average_rating
                FROM drivers d
                JOIN rides r ON r.driver_id = d.id
                WHERE r.status = 'completed' AND r.rating IS NOT NULL
                GROUP BY d.id, d.name
                HAVING AVG(r.rating) > (
                    SELECT AVG(rating)
                    FROM rides
                    WHERE status = 'completed' AND rating IS NOT NULL
                )
                ORDER BY average_rating DESC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def ride_count_by_day(self) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT date(end_time) AS bucket, COUNT(*) AS ride_count
                FROM rides
                WHERE status = 'completed' AND end_time IS NOT NULL
                GROUP BY date(end_time)
                ORDER BY bucket DESC
                LIMIT 30
                """
            ).fetchall()
        return [dict(row) for row in reversed(rows)]

