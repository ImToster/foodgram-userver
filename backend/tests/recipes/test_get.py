from tests.models import Recipe


async def test_get_recipe(api, user, create_recipe):
    created = await create_recipe(user)

    status, body = await api.get_recipe(created.id, token=user.token)

    assert status == 200
    recipe = Recipe.from_json(body)
    assert recipe.id == created.id
    assert recipe.author.id == user.id
    assert recipe.ingredients == created.ingredients


async def test_get_recipe_anonymous(api, user, create_recipe):
    created = await create_recipe(user)

    status, body = await api.get_recipe(created.id)

    assert status == 200
    recipe = Recipe.from_json(body)
    assert recipe.is_favorited is False
    assert recipe.is_in_shopping_cart is False
    assert recipe.author.is_subscribed is False


async def test_get_recipe_not_found(api):
    status, body = await api.get_recipe(999)

    assert status == 404
    assert body["code"] == "not_found"
