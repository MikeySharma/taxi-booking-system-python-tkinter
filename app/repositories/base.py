from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.db.connection import Database


class BaseRepository(ABC):
    """Shared data-access behaviour for concrete repositories.

    Encapsulation keeps the database connection in ``_db``.
    Inheritance lets ``UserRepository`` and ``BookingRepository`` reuse
    ``get_by_id``. Polymorphism lets that method call each subclass's own
    ``_map_row`` implementation at runtime.
    """

    table_name: str

    def __init__(self, database: Database):
        self._db = database

    @abstractmethod
    def _map_row(self, row: Any):
        """Convert one database row into the repository's model object."""

    def get_by_id(self, record_id: int):
        # table_name is a trusted class constant, never user input.
        row = self._db.fetch_one(
            f"SELECT * FROM {self.table_name} WHERE id = ?",
            (record_id,),
        )
        return self._map_row(row) if row else None
