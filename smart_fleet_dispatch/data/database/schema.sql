PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS drivers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    rating REAL NOT NULL CHECK (rating BETWEEN 0 AND 5),
    status TEXT NOT NULL CHECK (status IN ('available', 'busy', 'offline')),
    current_x REAL NOT NULL,
    current_y REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS passengers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS ride_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    passenger_id INTEGER NOT NULL,
    pickup_x REAL NOT NULL,
    pickup_y REAL NOT NULL,
    destination_x REAL NOT NULL,
    destination_y REAL NOT NULL,
    request_time TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'assigned', 'cancelled')),
    FOREIGN KEY (passenger_id) REFERENCES passengers(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS rides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    driver_id INTEGER NOT NULL,
    passenger_id INTEGER NOT NULL,
    request_id INTEGER NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT,
    distance REAL NOT NULL,
    price REAL NOT NULL,
    rating REAL CHECK (rating BETWEEN 0 AND 5),
    status TEXT NOT NULL CHECK (status IN ('active', 'completed', 'cancelled')),
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE CASCADE,
    FOREIGN KEY (passenger_id) REFERENCES passengers(id) ON DELETE CASCADE,
    FOREIGN KEY (request_id) REFERENCES ride_requests(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_drivers_status ON drivers(status);
CREATE INDEX IF NOT EXISTS idx_requests_status ON ride_requests(status);
CREATE INDEX IF NOT EXISTS idx_rides_driver_status ON rides(driver_id, status);
CREATE INDEX IF NOT EXISTS idx_rides_end_time ON rides(end_time);

-- Advanced SQL example: driver ranking with window function.
-- Used by AnalyticsRepository.driver_leaderboard().
-- RANK() communicates comparable placement while preserving ties.

-- Advanced SQL example: revenue analytics with GROUP BY, SUM, AVG.
-- Used by AnalyticsRepository.revenue_by_period().

-- Advanced SQL example: above-average drivers with a subquery.
-- Used by AnalyticsRepository.above_average_drivers().

-- Advanced SQL example: multi-table reporting with joins.
-- Used by RideRepository.history_for_passenger().

