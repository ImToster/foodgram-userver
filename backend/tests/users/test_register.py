import pytest

from tests.factories import DEFAULT_USER, make_user
from tests.models import User


async def test_register_returns_created_user(api):
    status, body = await api.register(DEFAULT_USER)

    assert status == 201
    user = User.from_json(body)
    assert user.id > 0
    assert user.email == DEFAULT_USER["email"]
    assert user.username == DEFAULT_USER["username"]
    assert user.first_name == DEFAULT_USER["first_name"]
    assert user.last_name == DEFAULT_USER["last_name"]


async def test_register_duplicate_email(api):
    await api.register(DEFAULT_USER)

    status, body = await api.register(make_user(username="another"))

    assert status == 409
    assert body["code"] == "email_taken"


async def test_register_duplicate_username(api):
    await api.register(DEFAULT_USER)

    status, body = await api.register(make_user(email="another@example.com"))

    assert status == 409
    assert body["code"] == "username_taken"


@pytest.mark.parametrize(
    "payload",
    [
        {key: value for key, value in DEFAULT_USER.items() if key != "password"},
        make_user(email="not-an-email"),
        make_user(password="short"),
        make_user(nickname="extra"),
    ],
    ids=["missing-password", "invalid-email", "short-password", "unknown-field"],
)
async def test_register_validation_error(api, payload):
    status, body = await api.register(payload)

    assert status == 400
    assert body["code"] == "validation_error"
