import os
import sqlite3
from contextlib import contextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

os.makedirs("data", exist_ok=True)  # в контейнере это /app/data — точка монтирования тома
DB = "data/todo.db"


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
        "CREATE TABLE IF NOT EXISTS items ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, "
        "description TEXT, completed INTEGER NOT NULL DEFAULT 0)"
    )


class ItemIn(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False


class Item(ItemIn):
    id: int


app = FastAPI(title="ToDo service")


@app.post("/items", response_model=Item, status_code=201)
def create_item(item: ItemIn):
    with db() as con:
        cur = con.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, item.completed),
        )
    return Item(id=cur.lastrowid, **item.model_dump())


@app.get("/items", response_model=list[Item])
def list_items():
    with db() as con:
        return [dict(r) for r in con.execute("SELECT * FROM items ORDER BY id")]


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    with db() as con:
        row = con.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Item not found")
    return dict(row)


@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, item: ItemIn):
    with db() as con:
        cur = con.execute(
            "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
            (item.title, item.description, item.completed, item_id),
        )
    if cur.rowcount == 0:
        raise HTTPException(404, "Item not found")
    return Item(id=item_id, **item.model_dump())


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    with db() as con:
        cur = con.execute("DELETE FROM items WHERE id = ?", (item_id,))
    if cur.rowcount == 0:
        raise HTTPException(404, "Item not found")
