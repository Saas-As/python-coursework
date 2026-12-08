# Docker + PostgreSQL

Небольшая БД для курсовой: PostgreSQL в Docker, доступ из приложения через SQLAlchemy 2.x.

## Быстрый старт

```bash
# 1. Скопировать переменные окружения
cp .env.example .env

# 2. Поднять PostgreSQL
docker compose up -d

# 3. Дождаться готовности
docker compose ps
# STATE должен быть healthy

# 4. Установить зависимости Python
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 5. Создать таблицы
python -m scripts.init_db

# 6. Проверить подключение
python -m scripts.check_db
```

## Полезные команды

```bash
# Логи БД
docker compose logs -f db

# Остановить
docker compose down

# Остановить и удалить данные
docker compose down -v

# Зайти в psql внутри контейнера
docker compose exec db psql -U minsky -d minsky
```

## Строка подключения

По умолчанию (см. `.env.example`):

```
postgresql+psycopg2://minsky:minsky_secret@localhost:5432/minsky
```

Приложение читает `DATABASE_URL` из `.env` (через `python-dotenv`).

## Модели

| Таблица    | Назначение                          |
|-------------|-------------------------------------|
| `programs`  | Сохранённые программы (инструкции)  |
| `runs`      | История запусков (вход/выход/шаги)  |

Схема создаётся вызовом `init_db()` (для разработки). Позже можно добавить Alembic.

## Дальше

После того как Docker и БД работают, можно подключать FastAPI (`/api/programs`, `/api/runs`) и связать с GUI.
