# URL Shortener — FastAPI + Kafka + Redis

Сервис коротких ссылок с аналитикой кликов:

- **FastAPI** — REST API (регистрация/логин, CRUD ссылок, редирект, аналитика)
- **PostgreSQL** — хранение пользователей, ссылок и «сырых» событий кликов
- **Redis** — кэш `short_code → long_url` перед редиректом
- **Kafka** — события кликов публикуются при редиректе и асинхронно обрабатываются отдельным consumer'ом

## Архитектура

```
Client → GET /{code} → Redis (cache) → 307 redirect
                     └→ Kafka topic "link-clicks" → consumer → Postgres.click_events
```

## Быстрый старт

1. Скопировать `.env.example` в `.env`:

   ```bash
   cp .env.example .env
   ```

2. Поднять всё окружение (схема БД создаётся автоматически при старте api):

   ```bash
   docker compose up -d --build
   ```

3. Проверить:

   ```bash
   curl http://localhost:8000/health
   ```

   Swagger UI: http://localhost:8000/docs

## Основные эндпоинты

| Метод | Путь                        | Описание                              |
|-------|-----------------------------|----------------------------------------|
| POST  | `/auth/register`            | Регистрация                            |
| POST  | `/auth/login`                | Логин, возвращает JWT                  |
| POST  | `/links`                    | Создать короткую ссылку (auth)         |
| GET   | `/links`                    | Список своих ссылок (auth)             |
| DELETE| `/links/{id}`               | Удалить ссылку (auth)                  |
| GET   | `/{short_code}`             | Редирект на длинный URL                |
| GET   | `/links/{id}/analytics`     | Аналитика по ссылке (auth, владелец)   |

## Локальная разработка / тесты

Тесты запускаются с хоста и подключаются к сервисам из docker-compose через проброшенные порты
(Postgres `5432`, Redis `6379`, Kafka `9094` — отдельный listener для внешних клиентов).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

docker compose up -d postgres redis kafka

pytest tests/ -v
```

(тесты сами создают схему БД при старте приложения — отдельно поднимать `api` не нужно)

## Структура проекта

```
app/                  # FastAPI-сервис (hot path: auth, links, redirect, analytics)
consumer/             # Kafka consumer: click-events → Postgres
tests/                 # pytest-тесты (auth, links, redirect)
docker-compose.yml     # postgres, redis, kafka, api, consumer
```
