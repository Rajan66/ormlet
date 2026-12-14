import logging

from base.connection import ConnectionManager
from managers.queryset import QuerySet


class Manager:
    """Model-level query manager exposing get() and all()."""

    def __init__(self, model) -> None:
        self.model = model

    def get(self, **kwargs):
        """Execute a SELECT * query filtered by keyword conditions.

        Returns a single raw row, or None when nothing matches.
        """
        query, params = QuerySet(self.model).get(**kwargs)
        with ConnectionManager() as connection:
            connection.cursor.execute(query, params)
            logging.info("Results retrieved.")
            return connection.cursor.fetchone()

    def all(self):
        """Execute a SELECT via QuerySet.all() and return all raw rows."""
        query, params = QuerySet(self.model).all()
        with ConnectionManager() as connection:
            connection.cursor.execute(query, params)
            logging.info("Results retrieved.")
            # TODO: should return queryset obj instead of result
            return connection.cursor.fetchall()
