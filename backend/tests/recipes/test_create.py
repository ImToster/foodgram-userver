import pytest

from tests.config import MEDIA_BUCKET, MEDIA_PUBLIC_URL
from tests.factories import DEFAULT_RECIPE, PNG_BYTES, make_recipe
from tests.models import Recipe


async def test_create_recipe(api, user, s3_mock_storage):
    status, body = await api.create_recipe(user.token, DEFAULT_RECIPE)

    assert status == 201
    recipe = Recipe.from_json(body)
    assert recipe.id > 0
    assert recipe.name == DEFAULT_RECIPE["name"]
    assert recipe.text == DEFAULT_RECIPE["text"]
    assert recipe.cooking_time == DEFAULT_RECIPE["cooking_time"]
    assert recipe.image.startswith(f"{MEDIA_PUBLIC_URL}/")
    assert recipe.is_favorited is False
    assert recipe.is_in_shopping_cart is False

    key = recipe.image.removeprefix(f"{MEDIA_PUBLIC_URL}/")
    stored = s3_mock_storage[MEDIA_BUCKET].get_object(key)
    assert stored is not None
    assert bytes(stored.data) == PNG_BYTES

    assert recipe.author.id == user.id
    assert recipe.author.email == user.email
    assert recipe.author.username == user.username
    assert recipe.author.is_subscribed is False
    assert recipe.author.avatar is None

    assert len(recipe.ingredients) == 1
    ingredient = recipe.ingredients[0]
    assert ingredient.id == 1
    assert ingredient.amount == 100
    assert ingredient.name
    assert ingredient.measurement_unit


async def test_create_recipe_with_multiple_ingredients(api, user):
    payload = make_recipe(
        ingredients=[
            {"id": 1, "amount": 100},
            {"id": 2, "amount": 50},
        ]
    )

    status, body = await api.create_recipe(user.token, payload)

    assert status == 201
    ingredients = Recipe.from_json(body).ingredients
    assert {item.id for item in ingredients} == {1, 2}


@pytest.mark.parametrize(
    "payload",
    [
        {key: value for key, value in DEFAULT_RECIPE.items() if key != "name"},
        make_recipe(ingredients=[]),
        make_recipe(ingredients=[{"id": 1, "amount": 0}]),
        make_recipe(nickname="extra"),
    ],
    ids=["missing-name", "empty-ingredients", "zero-amount", "unknown-field"],
)
async def test_create_recipe_validation_error(api, user, payload):
    status, body = await api.create_recipe(user.token, payload)

    assert status == 400
    assert body["code"] == "validation_error"


async def test_create_recipe_unknown_ingredient(api, user):
    payload = make_recipe(ingredients=[{"id": 999, "amount": 100}])

    status, body = await api.create_recipe(user.token, payload)

    assert status == 400
    assert body["code"] == "ingredient_not_found"


async def test_create_recipe_duplicate_ingredients(api, user):
    payload = make_recipe(
        ingredients=[
            {"id": 1, "amount": 100},
            {"id": 1, "amount": 50},
        ]
    )

    status, body = await api.create_recipe(user.token, payload)

    assert status == 400
    assert body["code"] == "duplicate_ingredients"


async def test_create_recipe_invalid_image(api, user):
    payload = make_recipe(image="aGVsbG8=")

    status, body = await api.create_recipe(user.token, payload)

    assert status == 400
    assert body["code"] == "invalid_image"
