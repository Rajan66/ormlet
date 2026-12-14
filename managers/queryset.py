from typing import TYPE_CHECKING

from psycopg import sql

if TYPE_CHECKING:
    from models import Model


class QuerySet:
    """Build raw SQL SELECT queries for a model; does not execute queries."""

    def __init__(self, model: Model):
        self.model = model

    def get(self, *_, **kwargs):
        """Build SELECT * FROM <table> with WHERE <col> = %s per kwarg.

        Returns a ``(query, params)`` pair. Positional args are ignored.
        """
        query = sql.SQL("SELECT * FROM {}").format(
            sql.Identifier(self.model._tablename)
        )
        params: list[object] = []

        if kwargs:
            conditions = [
                sql.SQL("{} = %s").format(sql.Identifier(key))
                for key in kwargs
            ]
            query = (
                query + sql.SQL(" WHERE ") + sql.SQL(" AND ").join(conditions)
            )
            params = list(kwargs.values())

        return query, tuple(params)

    def all(self):
        """Build SELECT <fields> FROM <table> with quoted identifiers.

        Returns a ``(query, params)`` pair; params is always empty here.
        """
        if self.model._fields:
            selected = sql.SQL(", ").join(
                sql.Identifier(field) for field in self.model._fields
            )
        else:
            selected = sql.SQL("*")

        query = sql.SQL("SELECT {} FROM {}").format(
            selected,
            sql.Identifier(self.model._tablename),
        )
        return query, ()
