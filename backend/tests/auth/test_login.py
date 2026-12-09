import pytest

from tests.factories import DEFAULT_USER


async def test_login_returns_token(api, user):
    status, body = await api.login(
        {"email": user.email, "password": user.password}
    )

    assert status == 200
    assert isinstance(body["auth_token"], str)
    assert body["auth_token"]


async def test_login_wrong_password(api, user):
    status, body = await api.login(
        {"email": user.email, "password": "wrong-password"}
    )

    assert status == 401
    assert body["code"] == "invalid_credentials"


async def test_login_unknown_email(api):
    status, body = await api.login(
        {"email": "nobody@example.com", "password": DEFAULT_USER["password"]}
    )

    assert status == 401
    assert body["code"] == "invalid_credentials"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"email": DEFAULT_USER["email"]},
        {"email": "not-an-email", "password": DEFAULT_USER["password"]},
    ],
    ids=["empty", "missing-password", "invalid-email"],
)
async def test_login_validation_error(api, payload):
    status, body = await api.login(payload)

    assert status == 400
    assert body["code"] == "validation_error"


async def test_logout(api, user):
    status, _ = await api.logout(user.token)

    assert status == 204
