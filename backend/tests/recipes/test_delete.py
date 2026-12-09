async def test_delete_recipe(api, user, create_recipe):
    created = await create_recipe(user)

    status, _ = await api.delete_recipe(user.token, created.id)

    assert status == 204

    status, body = await api.get_recipe(created.id)

    assert status == 404
    assert body["code"] == "not_found"


async def test_delete_recipe_forbidden(api, user, other_user, create_recipe):
    created = await create_recipe(user)

    status, body = await api.delete_recipe(other_user.token, created.id)

    assert status == 403
    assert body["code"] == "forbidden"


async def test_delete_recipe_not_found(api, user):
    status, body = await api.delete_recipe(user.token, 999)

    assert status == 404
    assert body["code"] == "not_found"
