from tests.models import SubscriptionPage, UserWithRecipes


async def test_subscribe(api, user, other_user):
    status, body = await api.subscribe(user.token, other_user.id)

    assert status == 201
    subscribed = UserWithRecipes.from_json(body)
    assert subscribed.id == other_user.id
    assert subscribed.is_subscribed is True
    assert subscribed.recipes == []
    assert subscribed.recipes_count == 0


async def test_subscribe_to_self(api, user):
    status, body = await api.subscribe(user.token, user.id)

    assert status == 400
    assert body["code"] == "cannot_subscribe_to_self"


async def test_subscribe_twice(api, user, other_user):
    await api.subscribe(user.token, other_user.id)

    status, body = await api.subscribe(user.token, other_user.id)

    assert status == 409
    assert body["code"] == "subscription_exists"


async def test_subscribe_to_unknown_user(api, user):
    status, body = await api.subscribe(user.token, 999)

    assert status == 404
    assert body["code"] == "not_found"


async def test_list_subscriptions(api, user, other_user):
    await api.subscribe(user.token, other_user.id)

    status, body = await api.subscriptions(user.token)

    assert status == 200
    page = SubscriptionPage.from_json(body)
    assert page.count == 1
    assert len(page.results) == 1
    assert page.results[0].id == other_user.id
    assert page.results[0].is_subscribed is True


async def test_list_subscriptions_embeds_recipes(
    api, user, other_user, create_recipe
):
    await create_recipe(other_user)
    second = await create_recipe(other_user, name="Щи")
    await api.subscribe(user.token, other_user.id)

    status, body = await api.subscriptions(user.token, recipes_limit=1)

    assert status == 200
    subscription = SubscriptionPage.from_json(body).results[0]
    assert subscription.recipes_count == 2
    assert len(subscription.recipes) == 1
    assert subscription.recipes[0].id == second.id


async def test_list_subscriptions_empty(api, user):
    status, body = await api.subscriptions(user.token)

    assert status == 200
    page = SubscriptionPage.from_json(body)
    assert page.count == 0
    assert page.results == []


async def test_unsubscribe(api, user, other_user):
    await api.subscribe(user.token, other_user.id)

    status, _ = await api.unsubscribe(user.token, other_user.id)

    assert status == 204

    status, body = await api.subscriptions(user.token)

    assert status == 200
    assert body["count"] == 0


async def test_unsubscribe_not_subscribed(api, user, other_user):
    status, body = await api.unsubscribe(user.token, other_user.id)

    assert status == 409
    assert body["code"] == "subscription_not_exists"


async def test_unsubscribe_from_self(api, user):
    status, body = await api.unsubscribe(user.token, user.id)

    assert status == 400
    assert body["code"] == "cannot_unsubscribe_from_self"
