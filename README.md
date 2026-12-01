# Shipment Tracker

Учебный сервис для создания и отслеживания отправлений, изменения их статусов и просмотра истории изменений.

Проект находится в разработке.

## Возможности

- Создание отправлений.
- Изменение статусов отправлений.
- Просмотр истории изменения статусов.
- Сохранение информации в PostgreSQL.
- Использование Kafka для событий отправлений.

## Технологии

- Python 3.13+
- FastAPI
- SQLAlchemy Async
- PostgreSQL 17
- Alembic
- Kafka / aiokafka
- Poetry
- pytest

## Локальный запуск

Понадобятся Python 3.13+, Poetry 2 и запущенный Docker Desktop.
Выполняй команды из каталога `shipments-api`.

### API и PostgreSQL

Если файла `.env` ещё нет, создай его из шаблона командой
`Copy-Item .env.example .env`. PostgreSQL будет доступен на порту `5433`.
Если меняешь пароль в `.env`, обнови его и в `DATABASE_URL`.

```powershell
poetry install
docker compose up -d --wait postgres
poetry run alembic upgrade head
poetry run uvicorn shipments_api.main:app --reload
```

Открой [документацию API](http://127.0.0.1:8000/docs). Там можно создать
отправление, сменить его статус и посмотреть историю.

### Публикация событий в Kafka

Для публикации событий о смене статуса запусти Kafka и relay в отдельном
терминале из того же каталога. Relay читает сохранённые события из
PostgreSQL и отправляет их в Kafka.

```powershell
docker compose -f ../infra/docker-compose.yaml up -d --wait kafka
poetry run python -m shipments_api.relay
```

С настройками из `.env.example` relay подключается к Kafka на
`localhost:9092` и публикует события в топик `shipment-events`.

## Структура проекта

- `src/shipments_api/` — исходный код приложения.
- `tests/` — автоматизированные тесты.
- `migrations/` — миграции Alembic.
- `docs/` — документация проекта.
- `docker-compose.yaml` — конфигурация PostgreSQL.
- `pyproject.toml` — зависимости и настройки инструментов.
- `.env.example` — пример переменных окружения.

## Обработка ошибок API

- **`404 Not Found`** — в базе нет отправления с указанным UUID. Этот статус возвращается при запросе отправления, просмотре его истории или попытке изменить его статус.
- **`409 Conflict`** — отправление существует, но запрошенный переход запрещён для его текущего статуса. Например, из `created` нельзя сразу перейти в `delivered`. Текущий статус и история при этом не меняются.

Оба обработчика возвращают сообщение об ошибке в строковом поле `detail`. Пример ответа `409 Conflict` при переходе из `created` в `delivered`.

```json
{
  "detail": "Shipment status transition from 'created' to 'delivered' is not allowed."
}
```

## Запуск через Docker Compose

Нужны Docker Desktop в режиме Linux containers, Docker Compose v2 и локальный
файл `.env`. В новой копии выполните `Copy-Item .env.example .env` и задайте
локальный пароль. При специальных символах в реквизитах задайте также
`COMPOSE_DATABASE_URL` с URL-кодированными реквизитами и адресом
`postgres:5432`. `DATABASE_URL` из примера остаётся адресом для запуска на Windows.

```powershell
docker compose config --quiet
docker build --progress=plain -t shipments-db-check:1.0 ./docker/db-check
docker image inspect shipments-db-check:1.0 --format '{{json .Config.Cmd}}'
docker compose up -d --build
docker compose ps -a
docker compose logs --tail=30 migrate db-check
docker compose exec -T api alembic current
```

PostgreSQL доступен контейнерам по имени `postgres:5432`, а Windows — по
`localhost:5433`. Kafka доступна relay по адресу `kafka:29092`. По завершении
миграций запускаются API, relay и db-check. Последний выводит имя базы и
количество таблиц в public и штатно завершается с кодом 0. FastAPI публикует
Swagger UI по адресу http://localhost:8000/docs. Порты хоста можно изменить
через `POSTGRES_HOST_PORT` и `API_HOST_PORT`; действующий том `postgres_data`
привязан к имени проекта Compose.

```powershell
$base = 'http://localhost:8000'
$s = Invoke-RestMethod "$base/shipments" -Method Post -ContentType application/json -Body '{"sender":"Practice 12","recipient":"Test recipient"}'
Invoke-RestMethod "$base/shipments/$($s.id)"
Invoke-RestMethod "$base/shipments/$($s.id)/status" -Method Patch -ContentType application/json -Body '{"status":"picked_up"}'
Invoke-RestMethod "$base/shipments/$($s.id)/history"

docker compose run --rm --no-deps -e DB_HOST=wrong-db.invalid db-check
docker compose run --rm --no-deps db-check
docker compose logs --tail=30 db-check
docker compose stop
docker compose start
```

Для опыта с кешем измените текст успешного сообщения в
`docker/db-check/check_db.py` и повторите `docker build`. Слой установки
зависимостей должен остаться кешированным. Верните исходное сообщение и
повторите сборку. Для отдельной учебной базы используйте явное имя проекта
(`-p shipments-pr12` после `docker compose`) и свободные порты хоста.
