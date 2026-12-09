from tests.factories import make_user
from tests.models import UserPage


async def test_list_users_returns_page(api, user, other_user):
    status, body = await api.list_users()

    assert status == 200
    page = UserPage.from_json(body)
    assert page.count == 2
    assert {item.id for item in page.results} == {user.id, other_user.id}
    assert all(item.is_subscribed is False for item in page.results)


async def test_list_users_marks_subscriptions(api, user, other_user):
    await api.subscribe(user.token, other_user.id)

    status, body = await api.list_users(token=user.token)

    assert status == 200
    page = UserPage.from_json(body)
    users = {item.id: item for item in page.results}
    assert users[other_user.id].is_subscribed is True
    assert users[user.id].is_subscribed is False


async def test_list_users_pagination(api):
    for index in range(7):
        status, _ = await api.register(
            make_user(
                email=f"user{index}@example.com",
                username=f"user{index}",
            )
        )
        assert status == 201

    status, body = await api.list_users(page=1)

    assert status == 200
    page = UserPage.from_json(body)
    assert page.count == 7
    assert len(page.results) == 6

    status, body = await api.list_users(page=2)

    assert status == 200
    assert len(UserPage.from_json(body).results) == 1


async def test_list_users_page_out_of_range(api, user):
    status, body = await api.list_users(page=2)

    assert status == 404
    assert body["code"] == "not_found"
