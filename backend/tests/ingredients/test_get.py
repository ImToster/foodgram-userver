from tests.models import Ingredient


async def test_get_ingredient(api):
    _, body = await api.list_ingredients(name="Мор")
    expected = Ingredient.from_json(body[0])

    status, body = await api.get_ingredient(expected.id)

    assert status == 200
    assert Ingredient.from_json(body) == expected


async def test_get_ingredient_not_found(api):
    status, body = await api.get_ingredient(999)

    assert status == 404
    assert body["code"] == "not_found"
