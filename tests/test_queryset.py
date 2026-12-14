import pytest

from managers.queryset import QuerySet


class FakeModel:
    _tablename = "food"
    _fields = {"name": object(), "origin": object()}


@pytest.fixture
def queryset():
    # TODO: fix type issue
    return QuerySet(FakeModel())  # type:ignore


@pytest.mark.parametrize(
    ("filters", "expected_sql", "expected_params"),
    [
        ({}, 'SELECT * FROM "food"', ()),
        (
            {"name": "momo"},
            'SELECT * FROM "food" WHERE "name" = %s',
            ("momo",),
        ),
        (
            {"name": "momo", "origin": "nepal"},
            'SELECT * FROM "food" WHERE "name" = %s AND "origin" = %s',
            ("momo", "nepal"),
        ),
    ],
)
def test_get_filters(queryset, filters, expected_sql, expected_params):
    query, params = queryset.get(**filters)
    assert query.as_string() == expected_sql
    assert params == expected_params


def test_get_does_not_embed_values_in_sql(queryset):
    payload = "x' OR '1'='1"
    query, params = queryset.get(name=payload)
    assert payload not in query.as_string()
    assert params == (payload,)


def test_all_selects_declared_fields(queryset):
    query, params = queryset.all()
    assert query.as_string() == 'SELECT "name", "origin" FROM "food"'
    assert params == ()


def test_all_with_no_fields_uses_star():
    class EmptyModel:
        _tablename = "empty"
        _fields = {}

    # TODO: fix type issue
    query, _ = QuerySet(EmptyModel()).all()  # type:ignore
    assert query.as_string() == 'SELECT * FROM "empty"'
