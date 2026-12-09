import pytest

from tests.models import Ingredient


async def test_list_ingredients(api):
    status, body = await api.list_ingredients()

    assert status == 200
    ingredients = [Ingredient.from_json(item) for item in body]
    assert len(ingredients) == 5
    assert all(item.id > 0 for item in ingredients)
    assert all(item.name for item in ingredients)
    assert all(item.measurement_unit for item in ingredients)


@pytest.mark.parametrize(
    "name",
    ["Мор", "мор"],
    ids=["prefix", "prefix-lowercase"],
)
async def test_list_ingredients_filters_by_name_prefix(api, name):
    status, body = await api.list_ingredients(name=name)

    assert status == 200
    assert [item["name"] for item in body] == ["Морковь"]


async def test_list_ingredients_ignores_partial_match(api):
    status, body = await api.list_ingredients(name="орков")

    assert status == 200
    assert body == []


async def test_list_ingredients_empty_name_returns_all(api):
    status, body = await api.list_ingredients(name="")

    assert status == 200
    assert len(body) == 5
