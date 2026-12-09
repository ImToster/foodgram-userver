from __future__ import annotations

import base64
from typing import Any

DEFAULT_PASSWORD = "password123"

DEFAULT_USER: dict[str, Any] = {
    "email": "user@example.com",
    "username": "user",
    "first_name": "Иван",
    "last_name": "Иванов",
    "password": DEFAULT_PASSWORD,
}

OTHER_USER: dict[str, Any] = {
    "email": "other@example.com",
    "username": "other",
    "first_name": "Пётр",
    "last_name": "Петров",
    "password": "otherpass123",
}

PNG_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABAgMAAABieywaAAAACVBMVEUAAAD///9fX1/S0ecC"
    "AAAACXBIWXMAAA7EAAAOxAGVKw4bAAAACklEQVQImWNoAAAAggCByxOyYQAAAABJRU5ErkJggg=="
)

PNG_BYTES = base64.b64decode(PNG_BASE64)

OTHER_PNG_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ"
    "/pLvAAAAAElFTkSuQmCC"
)

OTHER_PNG_BYTES = base64.b64decode(OTHER_PNG_BASE64)

DEFAULT_RECIPE: dict[str, Any] = {
    "name": "Борщ",
    "text": "Классический украинский суп.",
    "cooking_time": 90,
    "image": f"data:image/png;base64,{PNG_BASE64}",
    "ingredients": [{"id": 1, "amount": 100}],
}


def make_user(**overrides: Any) -> dict[str, Any]:
    return {**DEFAULT_USER, **overrides}


def make_recipe(**overrides: Any) -> dict[str, Any]:
    return {**DEFAULT_RECIPE, **overrides}
