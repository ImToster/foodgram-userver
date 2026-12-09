import pytest

from tests.api import assert_error

# Endpoints with `auth.required: true` in configs/static_config.yaml.
PROTECTED_ENDPOINTS = [
    ("GET", "/users/me/"),
    ("PUT", "/users/me/avatar/"),
    ("DELETE", "/users/me/avatar/"),
    ("GET", "/users/subscriptions/"),
    ("POST", "/users/{user_id}/subscribe/"),
    ("DELETE", "/users/{user_id}/subscribe/"),
    ("POST", "/users/set_password/"),
    ("POST", "/auth/token/logout/"),
    ("POST", "/recipes/"),
    ("PATCH", "/recipes/{recipe_id}/"),
    ("DELETE", "/recipes/{recipe_id}/"),
    ("POST", "/recipes/{recipe_id}/favorite/"),
    ("DELETE", "/recipes/{recipe_id}/favorite/"),
    ("POST", "/recipes/{recipe_id}/shopping_cart/"),
    ("DELETE", "/recipes/{recipe_id}/shopping_cart/"),
    ("GET", "/recipes/download_shopping_cart/"),
]


@pytest.mark.parametrize(
    "method, path",
    PROTECTED_ENDPOINTS,
    ids=[f"{method} {path}" for method, path in PROTECTED_ENDPOINTS],
)
async def test_protected_endpoints_require_token(api, other_user, method, path):
    response = await api.request(
        method,
        path.format(user_id=other_user.id, recipe_id=1),
    )

    assert_error(response, 401, "unauthorized")
