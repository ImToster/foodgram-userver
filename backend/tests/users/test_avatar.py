from tests.config import MEDIA_BUCKET, MEDIA_PUBLIC_URL
from tests.factories import PNG_BASE64, PNG_BYTES
from tests.models import User


async def test_set_avatar(api, user, s3_mock_storage):
    avatar = f"data:image/png;base64,{PNG_BASE64}"

    status, body = await api.set_avatar(user.token, avatar)

    assert status == 200
    avatar_url = body["avatar"]
    assert avatar_url.startswith(f"{MEDIA_PUBLIC_URL}/")

    key = avatar_url.removeprefix(f"{MEDIA_PUBLIC_URL}/")
    stored = s3_mock_storage[MEDIA_BUCKET].get_object(key)
    assert stored is not None
    assert bytes(stored.data) == PNG_BYTES


async def test_set_avatar_updates_profile(api, user):
    avatar = f"data:image/png;base64,{PNG_BASE64}"
    _, body = await api.set_avatar(user.token, avatar)

    status, me = await api.me(user.token)

    assert status == 200
    assert User.from_json(me).avatar == body["avatar"]


async def test_set_avatar_rejects_non_image(api, user):
    status, body = await api.set_avatar(user.token, "aGVsbG8=")

    assert status == 400
    assert body["code"] == "invalid_image"


async def test_set_avatar_rejects_invalid_base64(api, user):
    status, body = await api.set_avatar(user.token, "!!!not-base64!!!")

    assert status == 400
    assert body["code"] == "invalid_image"


async def test_delete_avatar(api, user):
    avatar = f"data:image/png;base64,{PNG_BASE64}"
    await api.set_avatar(user.token, avatar)

    status, _ = await api.delete_avatar(user.token)

    assert status == 204

    status, body = await api.me(user.token)

    assert status == 200
    assert User.from_json(body).avatar is None


async def test_delete_avatar_is_idempotent(api, user):
    status, _ = await api.delete_avatar(user.token)

    assert status == 204
