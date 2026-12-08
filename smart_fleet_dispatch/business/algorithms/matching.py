from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field

from smart_fleet_dispatch.models import Driver, RideRequest


@dataclass(order=True, slots=True)
class DriverCandidate:
    score: float
    driver_id: int = field(compare=False)
    distance: float = field(compare=False)
    active_rides: int = field(compare=False)
    rating: float = field(compare=False)


class RideMatchingAlgorithm:
    """
    Scores available drivers for a pending request.

    Complexity:
    Let n be the number of available drivers. Each driver score is O(1).
    Building the heap is O(n log n) using heappush, and selecting the best
    driver is O(1) after the heap is built. Overall complexity is O(n log n)
    with O(n) extra space. For a single best driver, a linear scan would be
    O(n), but the heap supports efficient ranked alternatives for dispatchers.
    """

    def __init__(
        self,
        distance_weight: float = 0.65,
        workload_weight: float = 1.25,
        rating_weight: float = 2.0,
    ) -> None:
        self._distance_weight = distance_weight
        self._workload_weight = workload_weight
        self._rating_weight = rating_weight

    def rank(
        self,
        request: RideRequest,
        drivers: list[Driver],
        active_ride_counts: dict[int, int],
    ) -> list[DriverCandidate]:
        heap: list[DriverCandidate] = []
        for driver in drivers:
            if driver.id is None:
                continue
            distance = math.dist((driver.current_x, driver.current_y), (request.pickup_x, request.pickup_y))
            active_rides = active_ride_counts.get(driver.id, 0)
            score = (
                self._distance_weight * distance
                + self._workload_weight * active_rides
                + self._rating_weight * (5 - driver.rating)
            )
            heapq.heappush(
                heap,
                DriverCandidate(
                    score=round(score, 3),
                    driver_id=driver.id,
                    distance=round(distance, 3),
                    active_rides=active_rides,
                    rating=driver.rating,
                ),
            )
        return [heapq.heappop(heap) for _ in range(len(heap))]

