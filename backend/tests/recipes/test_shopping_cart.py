from tests.models import Recipe, RecipeMinified


async def test_add_to_shopping_cart(api, user, create_recipe):
    recipe = await create_recipe(user)

    status, body = await api.add_to_shopping_cart(user.token, recipe.id)

    assert status == 201
    added = RecipeMinified.from_json(body)
    assert added.id == recipe.id
    assert added.name == recipe.name
    assert added.image == recipe.image
    assert added.cooking_time == recipe.cooking_time


async def test_get_recipe_marks_in_shopping_cart(api, user, create_recipe):
    recipe = await create_recipe(user)
    await api.add_to_shopping_cart(user.token, recipe.id)

    status, body = await api.get_recipe(recipe.id, token=user.token)

    assert status == 200
    fetched = Recipe.from_json(body)
    assert fetched.is_in_shopping_cart is True
    assert fetched.is_favorited is False


async def test_add_to_shopping_cart_twice(api, user, create_recipe):
    recipe = await create_recipe(user)
    await api.add_to_shopping_cart(user.token, recipe.id)

    status, body = await api.add_to_shopping_cart(user.token, recipe.id)

    assert status == 409
    assert body["code"] == "recipe_already_in_cart"


async def test_remove_from_shopping_cart(api, user, create_recipe):
    recipe = await create_recipe(user)
    await api.add_to_shopping_cart(user.token, recipe.id)

    status, _ = await api.remove_from_shopping_cart(user.token, recipe.id)

    assert status == 204

    status, body = await api.get_recipe(recipe.id, token=user.token)

    assert status == 200
    assert Recipe.from_json(body).is_in_shopping_cart is False


async def test_remove_from_shopping_cart_not_in_cart(api, user, create_recipe):
    recipe = await create_recipe(user)

    status, body = await api.remove_from_shopping_cart(user.token, recipe.id)

    assert status == 409
    assert body["code"] == "recipe_not_in_cart"


async def test_add_to_shopping_cart_unknown_recipe(api, user):
    status, body = await api.add_to_shopping_cart(user.token, 999)

    assert status == 404
    assert body["code"] == "not_found"
