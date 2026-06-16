from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.database.db import get_connection

router = APIRouter()


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    priority: Optional[str] = "medium"


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[str] = None


class TodoOut(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    priority: str
    created_at: str
    updated_at: str


def row_to_todo(row) -> TodoOut:
    return TodoOut(
        id=row[0],
        title=row[1],
        description=row[2] or "",
        completed=bool(row[3]),
        priority=row[4],
        created_at=row[5],
        updated_at=row[6],
    )


@router.get("/todos", response_model=list[TodoOut])
def list_todos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM todos ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [row_to_todo(r) for r in rows]


@router.post("/todos", response_model=TodoOut)
def create_todo(payload: TodoCreate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (title, description, priority) VALUES (?, ?, ?)",
        (payload.title, payload.description, payload.priority),
    )
    conn.commit()
    todo_id = cursor.lastrowid
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    return row_to_todo(row)


@router.get("/todos/{todo_id}", response_model=TodoOut)
def get_todo(todo_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Todo not found")
    return row_to_todo(row)


@router.put("/todos/{todo_id}", response_model=TodoOut)
def update_todo(todo_id: int, payload: TodoUpdate):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    existing = cursor.fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    fields = {}
    if payload.title is not None:
        fields["title"] = payload.title
    if payload.description is not None:
        fields["description"] = payload.description
    if payload.completed is not None:
        fields["completed"] = 1 if payload.completed else 0
    if payload.priority is not None:
        fields["priority"] = payload.priority

    if fields:
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values())
        cursor.execute(
            f"UPDATE todos SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (*values, todo_id),
        )
        conn.commit()

    cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()
    return row_to_todo(row)


@router.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    if not deleted:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"ok": True}
