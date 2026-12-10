from io import BytesIO

from pypdf import PdfReader

from tests.models import Recipe, RecipeMinified


def _pdf_text(content: bytes) -> str:
    reader = PdfReader(BytesIO(content))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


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


async def test_download_shopping_cart_empty(api, user):
    status, body = await api.download_shopping_cart(user.token)

    assert status == 400
    assert body["code"] == "shopping_cart_empty"


async def test_download_shopping_cart(api, user, create_recipe):
    recipe = await create_recipe(user)
    await api.add_to_shopping_cart(user.token, recipe.id)

    response = await api.download_shopping_cart(user.token)
    headers = {key.lower(): value for key, value in response.headers.items()}

    assert response.status == 200
    assert headers["content-type"].startswith("application/pdf")
    assert "attachment" in headers["content-disposition"]
    assert response.content.startswith(b"%PDF-")
    assert response.content.rstrip().endswith(b"%%EOF")

    text = _pdf_text(response.content)
    assert "Список ингредиентов" in text
    assert "Картофель" in text
    assert "100" in text


async def test_download_shopping_cart_sums_ingredients(api, user, create_recipe):
    first = await create_recipe(user, ingredients=[{"id": 1, "amount": 100}])
    second = await create_recipe(user, ingredients=[{"id": 1, "amount": 50}])
    await api.add_to_shopping_cart(user.token, first.id)
    await api.add_to_shopping_cart(user.token, second.id)

    response = await api.download_shopping_cart(user.token)

    assert response.status == 200
    text = _pdf_text(response.content)
    assert "Картофель" in text
    assert "150" in text
