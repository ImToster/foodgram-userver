from __future__ import annotations

import dataclasses
from collections.abc import Mapping
from typing import Any

from testsuite.utils.http import ClientResponse


@dataclasses.dataclass(frozen=True)
class ApiResponse:
    status: int
    json: Any = None
    content: bytes = b""
    headers: Mapping[str, str] = dataclasses.field(default_factory=dict)

    def __iter__(self):
        yield self.status
        yield self.json

    @property
    def code(self) -> str | None:
        if isinstance(self.json, dict):
            return self.json.get("code")
        return None

    def __repr__(self) -> str:
        return f"ApiResponse(status={self.status}, json={self.json!r})"


def assert_ok(response: ApiResponse, status: int = 200) -> Any:
    assert response.status == status, response
    return response.json


def assert_error(response: ApiResponse, status: int, code: str) -> Any:
    assert response.status == status, response
    assert response.code == code, response
    return response.json


def _wrap(response: ClientResponse) -> ApiResponse:
    payload = None
    if response.content:
        try:
            payload = response.json()
        except ValueError:
            payload = None

    return ApiResponse(
        status=response.status,
        json=payload,
        content=response.content,
        headers=dict(response.headers),
    )


def _query(**kwargs: Any) -> dict[str, Any]:
    return {key: value for key, value in kwargs.items() if value is not None}


def _flag(value: bool | None) -> str | None:
    if value is None:
        return None
    return "true" if value else "false"


class Api:
    def __init__(self, client: Any) -> None:
        self._client = client

    async def _request(
        self,
        method: str,
        path: str,
        *,
        token: str | None = None,
        json: Any = None,
        params: Mapping[str, Any] | None = None,
    ) -> ApiResponse:
        response = await self._client.request(
            method,
            path,
            json=json,
            params=params,
            bearer=token,
        )
        return _wrap(response)

    async def request(
        self,
        method: str,
        path: str,
        *,
        token: str | None = None,
        json: Any = None,
        params: Mapping[str, Any] | None = None,
    ) -> ApiResponse:
        return await self._request(
            method,
            path,
            token=token,
            json=json,
            params=params,
        )

    async def register(self, data: Mapping[str, Any]) -> ApiResponse:
        return await self._request("POST", "/users/", json=data)

    async def login(self, data: Mapping[str, Any]) -> ApiResponse:
        return await self._request("POST", "/auth/token/login/", json=data)

    async def logout(self, token: str | None = None) -> ApiResponse:
        return await self._request("POST", "/auth/token/logout/", token=token)

    async def me(self, token: str | None = None) -> ApiResponse:
        return await self._request("GET", "/users/me/", token=token)

    async def get_user(self, user_id: int, token: str | None = None) -> ApiResponse:
        return await self._request("GET", f"/users/{user_id}/", token=token)

    async def list_users(
        self,
        token: str | None = None,
        *,
        page: int | None = None,
        limit: int | None = None,
    ) -> ApiResponse:
        return await self._request(
            "GET",
            "/users/",
            token=token,
            params=_query(page=page, limit=limit),
        )

    async def set_avatar(self, token: str | None, avatar: str) -> ApiResponse:
        return await self._request(
            "PUT",
            "/users/me/avatar/",
            token=token,
            json={"avatar": avatar},
        )

    async def delete_avatar(self, token: str | None) -> ApiResponse:
        return await self._request("DELETE", "/users/me/avatar/", token=token)

    async def set_password(
        self,
        token: str | None,
        *,
        current_password: str,
        new_password: str,
    ) -> ApiResponse:
        return await self._request(
            "POST",
            "/users/set_password/",
            token=token,
            json={
                "current_password": current_password,
                "new_password": new_password,
            },
        )

    async def subscriptions(
        self,
        token: str | None,
        *,
        page: int | None = None,
        limit: int | None = None,
        recipes_limit: int | None = None,
    ) -> ApiResponse:
        return await self._request(
            "GET",
            "/users/subscriptions/",
            token=token,
            params=_query(page=page, limit=limit, recipes_limit=recipes_limit),
        )

    async def subscribe(
        self,
        token: str | None,
        user_id: int,
        *,
        recipes_limit: int | None = None,
    ) -> ApiResponse:
        return await self._request(
            "POST",
            f"/users/{user_id}/subscribe/",
            token=token,
            params=_query(recipes_limit=recipes_limit),
        )

    async def unsubscribe(self, token: str | None, user_id: int) -> ApiResponse:
        return await self._request(
            "DELETE",
            f"/users/{user_id}/subscribe/",
            token=token,
        )

    async def create_recipe(
        self,
        token: str | None,
        data: Mapping[str, Any],
    ) -> ApiResponse:
        return await self._request("POST", "/recipes/", token=token, json=data)

    async def get_recipe(
        self,
        recipe_id: int,
        token: str | None = None,
    ) -> ApiResponse:
        return await self._request(
            "GET", f"/recipes/{recipe_id}/", token=token
        )

    async def list_recipes(
        self,
        token: str | None = None,
        *,
        page: int | None = None,
        limit: int | None = None,
        author: int | None = None,
        is_favorited: bool | None = None,
        is_in_shopping_cart: bool | None = None,
    ) -> ApiResponse:
        return await self._request(
            "GET",
            "/recipes/",
            token=token,
            params=_query(
                page=page,
                limit=limit,
                author=author,
                is_favorited=_flag(is_favorited),
                is_in_shopping_cart=_flag(is_in_shopping_cart),
            ),
        )

    async def update_recipe(
        self,
        token: str | None,
        recipe_id: int,
        data: Mapping[str, Any],
    ) -> ApiResponse:
        return await self._request(
            "PATCH", f"/recipes/{recipe_id}/", token=token, json=data
        )

    async def delete_recipe(
        self,
        token: str | None,
        recipe_id: int,
    ) -> ApiResponse:
        return await self._request(
            "DELETE", f"/recipes/{recipe_id}/", token=token
        )

    async def add_favorite(
        self,
        token: str | None,
        recipe_id: int,
    ) -> ApiResponse:
        return await self._request(
            "POST", f"/recipes/{recipe_id}/favorite/", token=token
        )

    async def remove_favorite(
        self,
        token: str | None,
        recipe_id: int,
    ) -> ApiResponse:
        return await self._request(
            "DELETE", f"/recipes/{recipe_id}/favorite/", token=token
        )

    async def add_to_shopping_cart(
        self,
        token: str | None,
        recipe_id: int,
    ) -> ApiResponse:
        return await self._request(
            "POST", f"/recipes/{recipe_id}/shopping_cart/", token=token
        )

    async def remove_from_shopping_cart(
        self,
        token: str | None,
        recipe_id: int,
    ) -> ApiResponse:
        return await self._request(
            "DELETE", f"/recipes/{recipe_id}/shopping_cart/", token=token
        )

    async def download_shopping_cart(self, token: str | None) -> ApiResponse:
        return await self._request(
            "GET", "/recipes/download_shopping_cart", token=token
        )

    async def list_ingredients(self, name: str | None = None) -> ApiResponse:
        return await self._request(
            "GET", "/ingredients/", params=_query(name=name)
        )

    async def get_ingredient(self, ingredient_id: int) -> ApiResponse:
        return await self._request("GET", f"/ingredients/{ingredient_id}/")
