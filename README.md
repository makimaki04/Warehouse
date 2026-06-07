# warehouse-pubsub

Тестовое задание: складские операции на FastAPI, PostgreSQL и Redis Streams.

В проекте два сервиса:

- API принимает поступления/расходы и отдает остатки.
- Worker читает события из Redis и обновляет агрегаты в БД.

## Что используется

- Python 3.10+
- FastAPI
- PostgreSQL
- Redis Streams
- SQLAlchemy Core + asyncpg
- Alembic
- Docker Compose

## Запуск через Docker

```bash
docker compose up --build -d
```

Поднимутся:

- `warehouse_api` - FastAPI;
- `warehouse_worker` - обработчик событий;
- `warehouse_db` - PostgreSQL;
- `warehouse_redis` - Redis.

Миграции применяются автоматически при старте API.

Swagger:

```text
http://localhost:8000/docs
```
Остановить:

```bash
docker compose down
```

## Wheel

Собрать пакет:

```bash
python -m build
```

Установить wheel:

```bash
pip install dist/warehouse_pubsub-0.1.0-py3-none-any.whl
```

Посмотреть содержимое:

```bash
python -m zipfile -l dist/warehouse_pubsub-0.1.0-py3-none-any.whl
```

## Локальный запуск

Создать venv:

```bash
python -m venv venv
```

Активировать:

```bash
venv\Scripts\Activate.ps1
```

Установить зависимости:

```bash
pip install -e ".[dev]"
```

Создать `.env` из `.env.example`.

Минимально нужны:

```text
DATABASE_DSN=postgresql+asyncpg://warehouse:warehouse@localhost:5432/warehouse
REDIS_DSN=redis://localhost:6379/0
```

Накатить миграции:

```bash
alembic upgrade head
```

Запустить API:

```bash
uvicorn app.main:app --reload
```

Запустить worker во втором терминале:

```bash
python -m app.worker.main
```

## Ручки

Поступление:

```bash
POST /api/v1/receipts
```

```json
{
  "sku": "A-100",
  "qty": 50,
  "warehouse": "WH-1"
}
```

Расход:

```bash
POST /api/v1/issues
```

```json
{
  "sku": "A-100",
  "qty": 20,
  "warehouse": "WH-1"
}
```

Остатки по складу:

```bash
GET /api/v1/stock?warehouse=WH-1
```

Остаток конкретного SKU:

```bash
GET /api/v1/stock?warehouse=WH-1&sku=A-100
```

Агрегированная статистика:

```bash
GET /api/v1/stock/summary?top_n=5
```

## Redis

Используются Redis Streams.

Поток один:

```text
inventory.events
```

Тип события лежит внутри сообщения:

- `receipt`
- `issue`

Worker читает события через consumer group:

```text
stock_events_group
```

Сообщение подтверждается только после успешной обработки. Если worker упал,
неподтвержденные сообщения остаются в состоянии pending и потом перечитываются
еще раз через `XAUTOCLAIM`.

Redis в Docker запускается с AOF, чтобы stream сохранился после перезапуска
Redis.

Для большей отказоустойчивости следующим шагом можно было бы добавить outbox
перед публикацией события в Redis.

## База данных

Основные таблицы:

- `stock_events` - все операции поступления и расхода.
- `stock_agg` - текущие остатки по паре `warehouse + sku`.

Запросы написаны через SQLAlchemy Core. ORM не используется.

В `GET /stock/summary` есть:

- `GROUP BY` по складам;
- подзапрос для `top_skus`.

## Проверки

Запустить тесты:

```bash
pytest
```

Запустить все проверки:

```bash
pre-commit run --all-files
```
