from tests.models import Recipe, RecipeMinified


async def test_add_favorite(api, user, create_recipe):
    recipe = await create_recipe(user)

    status, body = await api.add_favorite(user.token, recipe.id)

    assert status == 201
    favorite = RecipeMinified.from_json(body)
    assert favorite.id == recipe.id
    assert favorite.name == recipe.name
    assert favorite.image == recipe.image
    assert favorite.cooking_time == recipe.cooking_time


async def test_get_recipe_marks_favorited(api, user, create_recipe):
    recipe = await create_recipe(user)
    await api.add_favorite(user.token, recipe.id)

    status, body = await api.get_recipe(recipe.id, token=user.token)

    assert status == 200
    fetched = Recipe.from_json(body)
    assert fetched.is_favorited is True
    assert fetched.is_in_shopping_cart is False


async def test_add_favorite_twice(api, user, create_recipe):
    recipe = await create_recipe(user)
    await api.add_favorite(user.token, recipe.id)

    status, body = await api.add_favorite(user.token, recipe.id)

    assert status == 409
    assert body["code"] == "recipe_already_favorited"


async def test_remove_favorite(api, user, create_recipe):
    recipe = await create_recipe(user)
    await api.add_favorite(user.token, recipe.id)

    status, _ = await api.remove_favorite(user.token, recipe.id)

    assert status == 204

    status, body = await api.get_recipe(recipe.id, token=user.token)

    assert status == 200
    assert Recipe.from_json(body).is_favorited is False


async def test_remove_favorite_not_favorited(api, user, create_recipe):
    recipe = await create_recipe(user)

    status, body = await api.remove_favorite(user.token, recipe.id)

    assert status == 409
    assert body["code"] == "recipe_not_favorited"


async def test_add_favorite_unknown_recipe(api, user):
    status, body = await api.add_favorite(user.token, 999)

    assert status == 404
    assert body["code"] == "not_found"
