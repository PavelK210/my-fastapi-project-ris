import os
import secrets
import sqlite3
from contextlib import contextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

os.makedirs("data", exist_ok=True)  # в контейнере это /app/data — точка монтирования тома
DB = "data/shorturl.db"


@contextmanager
def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        with con:  # commit при успехе, rollback при ошибке
            yield con
    finally:
        con.close()


with db() as con:
    con.execute(
        "CREATE TABLE IF NOT EXISTS urls ("
        "short_id TEXT PRIMARY KEY, full_url TEXT NOT NULL, "
        "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
    )


class UrlIn(BaseModel):
    url: HttpUrl  # невалидный URL -> 422


app = FastAPI(title="Short URL service")


@app.post("/shorten", status_code=201)
def shorten(body: UrlIn, request: Request):
    while True:
        short_id = secrets.token_urlsafe(4)  # 6 символов
        try:
            with db() as con:
                con.execute(
                    "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
                    (short_id, str(body.url)),
                )
            break
        except sqlite3.IntegrityError:  # такой id уже есть — генерируем другой
            continue
    return {"short_id": short_id, "short_url": f"{request.base_url}{short_id}"}


def find(short_id: str):
    with db() as con:
        row = con.execute("SELECT * FROM urls WHERE short_id = ?", (short_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Short URL not found")
    return row


@app.get("/stats/{short_id}")
def stats(short_id: str):
    return dict(find(short_id))


@app.get("/{short_id}")
def redirect(short_id: str):
    return RedirectResponse(find(short_id)["full_url"])
