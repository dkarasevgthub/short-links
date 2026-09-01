# Сервис коротких ссылок

Сервис коротких ссылок с аналитикой кликов. Пет-проект, чтобы пощупать связку FastAPI + Redis + Kafka.

Идея: редирект должен быть быстрым, поэтому запись клика для аналитики не блокирует ответ —
она улетает в Kafka, а Postgres пишет отдельный процесс-consumer.

```
                         Redis (hit)
                       ┌──────────────► 307 redirect
                       │
  GET /{code} ─────────┤
                       │
                       └──► Postgres (miss, прогреть кэш) ──► 307 redirect
                       │
                       └──► Kafka "link-clicks" ──► consumer ──► Postgres.click_events
                                                                        │
  GET /links/{id}/analytics ◄───────────────────────────────── агрегация на лету
```

## Эндпоинты

```
POST   /auth/register          регистрация
POST   /auth/login             логин, отдаёт JWT

POST   /links                  создать короткую ссылку        (auth)
GET    /links                  список своих ссылок            (auth)
DELETE /links/{id}             удалить ссылку                 (auth)
GET    /links/{id}/analytics   аналитика по ссылке            (auth, только владелец)

GET    /{short_code}           редирект на длинный URL
```
# short-link
