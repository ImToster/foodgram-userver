from tests.config import MEDIA_BUCKET, MEDIA_PUBLIC_URL
from tests.factories import OTHER_PNG_BASE64, OTHER_PNG_BYTES
from tests.models import Recipe


async def test_update_recipe(api, user, create_recipe):
    created = await create_recipe(user)

    status, body = await api.update_recipe(
        user.token,
        created.id,
        {"name": "Щи", "cooking_time": 60},
    )

    assert status == 200
    updated = Recipe.from_json(body)
    assert updated.id == created.id
    assert updated.name == "Щи"
    assert updated.cooking_time == 60
    assert updated.text == created.text
    assert updated.ingredients == created.ingredients


async def test_update_recipe_ingredients(api, user, create_recipe):
    created = await create_recipe(user)

    status, body = await api.update_recipe(
        user.token,
        created.id,
        {"ingredients": [{"id": 2, "amount": 30}]},
    )

    assert status == 200
    ingredients = Recipe.from_json(body).ingredients
    assert [(item.id, item.amount) for item in ingredients] == [(2, 30)]


async def test_update_recipe_image(api, user, create_recipe, s3_mock_storage):
    created = await create_recipe(user)
    image = f"data:image/png;base64,{OTHER_PNG_BASE64}"

    status, body = await api.update_recipe(
        user.token,
        created.id,
        {"image": image},
    )

    assert status == 200
    updated = Recipe.from_json(body)

    key = updated.image.removeprefix(f"{MEDIA_PUBLIC_URL}/")
    stored = s3_mock_storage[MEDIA_BUCKET].get_object(key)
    assert stored is not None
    assert bytes(stored.data) == OTHER_PNG_BYTES


async def test_update_recipe_forbidden(api, user, other_user, create_recipe):
    created = await create_recipe(user)

    status, body = await api.update_recipe(
        other_user.token,
        created.id,
        {"name": "Щи"},
    )

    assert status == 403
    assert body["code"] == "forbidden"


async def test_update_recipe_not_found(api, user):
    status, body = await api.update_recipe(
        user.token,
        999,
        {"name": "Щи"},
    )

    assert status == 404
    assert body["code"] == "not_found"
