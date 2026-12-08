from __future__ import annotations

from abc import ABC

from smart_fleet_dispatch.data.database.connection import DatabaseManager


class BaseRepository(ABC):
    """Base class shared by repositories through composition."""

    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

