from tests.models import User


async def test_me_returns_current_user(api, user):
    status, body = await api.me(user.token)

    assert status == 200
    me = User.from_json(body)
    assert me.id == user.id
    assert me.email == user.email
    assert me.username == user.username
    assert me.is_subscribed is False
    assert me.avatar is None


async def test_me_rejects_invalid_token(api):
    status, body = await api.me("invalid-token")

    assert status == 401
    assert body["code"] == "unauthorized"
