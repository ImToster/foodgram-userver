async def test_set_password(api, user):
    status, _ = await api.set_password(
        user.token,
        current_password=user.password,
        new_password="new-password-123",
    )

    assert status == 204

    status, body = await api.login(
        {"email": user.email, "password": user.password}
    )

    assert status == 401
    assert body["code"] == "invalid_credentials"

    status, body = await api.login(
        {"email": user.email, "password": "new-password-123"}
    )

    assert status == 200
    assert body["auth_token"]


async def test_set_password_wrong_current(api, user):
    status, body = await api.set_password(
        user.token,
        current_password="wrong-password",
        new_password="new-password-123",
    )

    assert status == 400
    assert body["code"] == "invalid_current_password"


async def test_set_password_too_short(api, user):
    status, body = await api.set_password(
        user.token,
        current_password=user.password,
        new_password="short",
    )

    assert status == 400
    assert body["code"] == "validation_error"
