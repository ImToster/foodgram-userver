from tests.models import RecipePage


async def test_list_recipes_empty(api):
    status, body = await api.list_recipes()

    assert status == 200
    page = RecipePage.from_json(body)
    assert page.count == 0
    assert page.results == []


async def test_list_recipes_returns_page(api, user, other_user, create_recipe):
    first = await create_recipe(user)
    second = await create_recipe(other_user, name="Щи")

    status, body = await api.list_recipes()

    assert status == 200
    page = RecipePage.from_json(body)
    assert page.count == 2
    assert {item.id for item in page.results} == {first.id, second.id}


async def test_list_recipes_filter_by_author(api, user, other_user, create_recipe):
    own = await create_recipe(user)
    await create_recipe(other_user, name="Щи")

    status, body = await api.list_recipes(author=user.id)

    assert status == 200
    page = RecipePage.from_json(body)
    assert page.count == 1
    assert [item.id for item in page.results] == [own.id]


async def test_list_recipes_filter_favorited(api, user, create_recipe):
    favorite = await create_recipe(user)
    other = await create_recipe(user, name="Щи")
    await api.add_favorite(user.token, favorite.id)

    status, body = await api.list_recipes(user.token, is_favorited=True)

    assert status == 200
    page = RecipePage.from_json(body)
    assert {item.id for item in page.results} == {favorite.id}
    assert page.results[0].is_favorited is True

    status, body = await api.list_recipes(user.token, is_favorited=False)

    assert status == 200
    page = RecipePage.from_json(body)
    assert {item.id for item in page.results} == {other.id}


async def test_list_recipes_filter_shopping_cart(api, user, create_recipe):
    in_cart = await create_recipe(user)
    other = await create_recipe(user, name="Щи")
    await api.add_to_shopping_cart(user.token, in_cart.id)

    status, body = await api.list_recipes(user.token, is_in_shopping_cart=True)

    assert status == 200
    page = RecipePage.from_json(body)
    assert {item.id for item in page.results} == {in_cart.id}
    assert page.results[0].is_in_shopping_cart is True

    status, body = await api.list_recipes(user.token, is_in_shopping_cart=False)

    assert status == 200
    page = RecipePage.from_json(body)
    assert {item.id for item in page.results} == {other.id}


async def test_list_recipes_pagination(api, user, create_recipe):
    for index in range(7):
        await create_recipe(user, name=f"Рецепт {index}")

    status, body = await api.list_recipes()

    assert status == 200
    page = RecipePage.from_json(body)
    assert page.count == 7
    assert len(page.results) == 6

    status, body = await api.list_recipes(page=2)

    assert status == 200
    assert len(RecipePage.from_json(body).results) == 1


async def test_list_recipes_page_out_of_range(api, user, create_recipe):
    await create_recipe(user)

    status, body = await api.list_recipes(page=2)

    assert status == 404
    assert body["code"] == "not_found"
