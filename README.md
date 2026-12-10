# Проект «Фудграм» на userver

[![CI](https://github.com/ImToster/foodgram-userver/actions/workflows/ci.yml/badge.svg)](https://github.com/ImToster/foodgram-userver/actions/workflows/ci.yml)

## Описание

Проект «Фудграм» — сайт, на котором пользователи будут публиковать свои рецепты, добавлять чужие рецепты в избранное и подписываться на публикации других авторов. Зарегистрированным пользователям также будет доступен сервис «Список покупок». Он позволит создавать список продуктов, которые нужно купить для приготовления выбранных блюд.

## Стек технологий

- Backend: C++, userver, PostgreSQL, S3 (silo)
- Авторизация: JWT (userver, секрет из конфига, срок действия 7 дней)
- PDF: PDF-Writer (PDFHummus)
- Кодогенерация (chaotic, userver):
  - OpenAPI → C++-структуры запросов с валидацией полей (`backend/docs/api/openapi-schema.yml`)
  - SQL → типизированные запросы и row-структуры (`backend/postgresql/queries/`)
- Тесты: функциональные (`pytest-userver`), реальный PostgreSQL и мок S3 (`backend/tests/`)
- CI: сборка и прогон тестов в контейнере `ubuntu-22.04-userver-pg-dev:v3.3`
- Frontend: React
- Контейнеризация: Docker Compose
- Web-сервер: Nginx

## Запуск проекта

```bash
docker compose up --build -d
```

Для остановки контейнеров выполнить:
```bash
docker compose down
```

## Доступ к проекту
- Главная страница: http://localhost
- API: http://localhost/api/
