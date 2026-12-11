# my-fastapi-project

Два микросервиса на FastAPI с хранением данных в SQLite:

| Сервис | Папка | Порт | Эндпоинты |
|---|---|---|---|
| ToDo | `todo_app/` | 8000 | `POST /items`, `GET /items`, `GET/PUT/DELETE /items/{item_id}` |
| Short URL | `shorturl_app/` | 8001 | `POST /shorten`, `GET /{short_id}` (редирект), `GET /stats/{short_id}` |

Документация Swagger — `/docs` у каждого сервиса. База лежит в `data/` рядом с `main.py`
(в контейнере — `/app/data`, туда монтируется том). Таблица создаётся при старте автоматически.

## Локальный запуск (без Docker)

```bash
cd todo_app            # или shorturl_app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --port 8000     # shorturl_app — --port 8001
```

## Запуск через Docker

```bash
docker volume create todo_data
docker volume create shorturl_data

docker build -t todo-service todo_app/
docker build -t shorturl-service shorturl_app/

docker run -d -p 8000:80 -v todo_data:/app/data todo-service
docker run -d -p 8001:80 -v shorturl_data:/app/data shorturl-service
```

Готовые образы с Docker Hub ([todo-service](https://hub.docker.com/r/pavelk210/todo-service), [shorturl-service](https://hub.docker.com/r/pavelk210/shorturl-service), платформа linux/amd64):

```bash
docker run -d -p 8000:80 -v todo_data:/app/data pavelk210/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data pavelk210/shorturl-service:latest
```

## Проверка

```bash
# ToDo
curl -X POST localhost:8000/items -H 'Content-Type: application/json' -d '{"title":"Купить молоко"}'
curl localhost:8000/items

# Short URL
curl -X POST localhost:8001/shorten -H 'Content-Type: application/json' -d '{"url":"https://example.com"}'
curl -i localhost:8001/<short_id>          # 307 Location: https://example.com/
curl localhost:8001/stats/<short_id>
```

Всё сразу: `./smoke_test.sh` создаёт данные и проверяет ответы; после `docker rm -f` и
повторного `docker run` с теми же томами `./smoke_test.sh check` показывает, что данные сохранились.
Пример вывода — [`test_output.txt`](test_output.txt).
