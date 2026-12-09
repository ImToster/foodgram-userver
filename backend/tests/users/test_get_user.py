from tests.models import User


async def test_get_user(api, user, other_user):
    status, body = await api.get_user(other_user.id, token=user.token)

    assert status == 200
    fetched = User.from_json(body)
    assert fetched.id == other_user.id
    assert fetched.email == other_user.email
    assert fetched.is_subscribed is False


async def test_get_user_anonymous(api, user):
    status, body = await api.get_user(user.id)

    assert status == 200
    assert User.from_json(body).id == user.id


async def test_get_user_marks_subscription(api, user, other_user):
    await api.subscribe(user.token, other_user.id)

    status, body = await api.get_user(other_user.id, token=user.token)

    assert status == 200
    assert User.from_json(body).is_subscribed is True


async def test_get_user_not_found(api):
    status, body = await api.get_user(999)

    assert status == 404
    assert body["code"] == "not_found"
