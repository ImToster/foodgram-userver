from __future__ import annotations

import dataclasses
from typing import Any


def _model_args(
    cls: type,
    data: dict[str, Any],
    *,
    exclude: set[str] | None = None,
) -> dict[str, Any]:
    names = {field.name for field in dataclasses.fields(cls)}
    names -= exclude or set()
    return {key: value for key, value in data.items() if key in names}


@dataclasses.dataclass(frozen=True)
class RecipeMinified:
    id: int
    name: str
    image: str
    cooking_time: int

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "RecipeMinified":
        return cls(**_model_args(cls, data))


@dataclasses.dataclass(frozen=True)
class Ingredient:
    id: int
    name: str
    measurement_unit: str

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "Ingredient":
        return cls(**_model_args(cls, data))


@dataclasses.dataclass(frozen=True)
class IngredientInRecipe(Ingredient):
    amount: int

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "IngredientInRecipe":
        return cls(**_model_args(cls, data))


@dataclasses.dataclass(frozen=True)
class User:
    id: int
    email: str
    username: str
    first_name: str
    last_name: str
    is_subscribed: bool = False
    avatar: str | None = None

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "User":
        return cls(**_model_args(cls, data))


@dataclasses.dataclass(frozen=True)
class UserWithRecipes(User):
    recipes: list[RecipeMinified] = dataclasses.field(default_factory=list)
    recipes_count: int = 0

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "UserWithRecipes":
        return cls(
            **_model_args(cls, data, exclude={"recipes", "recipes_count"}),
            recipes=[
                RecipeMinified.from_json(item) for item in data.get("recipes", [])
            ],
            recipes_count=data.get("recipes_count", 0),
        )


@dataclasses.dataclass(frozen=True)
class UserPage:
    count: int
    results: list[User]

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "UserPage":
        return cls(
            count=data["count"],
            results=[User.from_json(item) for item in data["results"]],
        )


@dataclasses.dataclass(frozen=True)
class SubscriptionPage:
    count: int
    results: list[UserWithRecipes]

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "SubscriptionPage":
        return cls(
            count=data["count"],
            results=[UserWithRecipes.from_json(item) for item in data["results"]],
        )


@dataclasses.dataclass(frozen=True)
class Recipe:
    id: int
    author: User
    ingredients: list[IngredientInRecipe]
    is_favorited: bool
    is_in_shopping_cart: bool
    name: str
    image: str
    text: str
    cooking_time: int

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "Recipe":
        return cls(
            **_model_args(cls, data, exclude={"author", "ingredients"}),
            author=User.from_json(data["author"]),
            ingredients=[
                IngredientInRecipe.from_json(item)
                for item in data["ingredients"]
            ],
        )


@dataclasses.dataclass(frozen=True)
class RecipePage:
    count: int
    results: list[Recipe]

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "RecipePage":
        return cls(
            count=data["count"],
            results=[Recipe.from_json(item) for item in data["results"]],
        )


@dataclasses.dataclass(frozen=True)
class AuthorizedUser:
    id: int
    email: str
    username: str
    first_name: str
    last_name: str
    password: str
    token: str

    @classmethod
    def from_user(
        cls,
        user: User,
        *,
        password: str,
        token: str,
    ) -> "AuthorizedUser":
        return cls(
            id=user.id,
            email=user.email,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            password=password,
            token=token,
        )
