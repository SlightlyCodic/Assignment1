"""
A simple To-Do List CRUD API built with FastAPI.

Run it with:
    uvicorn main:app --reload

Then open the interactive docs at:
    http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(title="To-Do List API", version="1.0.0")


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------
class Task(BaseModel):
    """A task as it is stored and returned to the client."""
    id: int
    title: str
    done: bool = False


class TaskCreate(BaseModel):
    """Body accepted when creating a task (POST)."""
    title: str = Field(..., min_length=1, description="The task title (required, non-empty).")


class TaskUpdate(BaseModel):
    """Body accepted when updating a task (PUT)."""
    title: str = Field(..., min_length=1, description="The updated task title (required, non-empty).")
    done: bool = Field(..., description="The updated done status.")


# ---------------------------------------------------------------------------
# In-memory "database"
# ---------------------------------------------------------------------------

# The default set of tasks the app starts with. Reset restores exactly this state.
SEED_TASKS: list[tuple[str, bool]] = [
    ("Buy groceries", False),
    ("Read a book", True),
    ("Write some code", False),
]

tasks: dict[int, Task] = {}
_next_id: int = 1


def _get_next_id() -> int:
    """Return the next id and advance the counter."""
    global _next_id
    new_id = _next_id
    _next_id += 1
    return new_id


def _load_seed_tasks() -> None:
    """Clear the store and (re)load the default seed tasks with fresh ids."""
    global _next_id
    tasks.clear()
    _next_id = 1
    for title, done in SEED_TASKS:
        new_id = _get_next_id()
        tasks[new_id] = Task(id=new_id, title=title, done=done)


# Load the starting tasks when the app boots.
_load_seed_tasks()


# ---------------------------------------------------------------------------
# Meta routes
# ---------------------------------------------------------------------------
@app.get("/")
def root():
    """Root route: a short description of the API."""
    return {
        "name": "To-Do List API",
        "version": "1.0.0",
        "description": (
            "A simple CRUD API for managing a to-do list. "
            "Each task has an id, a title and a done status."
        ),
        "endpoints": {
            "GET /tasks": "List all tasks",
            "GET /tasks/{task_id}": "Get a single task by id",
            "POST /tasks": "Create a new task (send a title)",
            "PUT /tasks/{task_id}": "Update a task's title and done status",
            "DELETE /tasks/{task_id}": "Delete a task by id",
            "GET /stats": "Get total, completed and pending task counts",
            "POST /reset": "Clear all tasks and reset the id counter",
            "GET /health": "Health check",
        },
    }


@app.get("/health")
def health():
    """Health check route."""
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# CRUD routes
# ---------------------------------------------------------------------------
@app.get("/tasks", response_model=list[Task])
def list_tasks():
    """Return the list of all tasks."""
    return list(tasks.values())


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    """Return a specific task by its id, or 404 if it does not exist."""
    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return task


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate):
    """
    Create a new task.

    - Auto-assigns the next id.
    - Sets done to False.
    - Returns 201 on success.
    - Returns 400 if the title is missing or empty (handled by validation below).
    """
    # Guard against titles that are only whitespace (Pydantic already blocks empty).
    if not payload.title.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title must not be empty",
        )

    new_id = _get_next_id()
    task = Task(id=new_id, title=payload.title, done=False)
    tasks[new_id] = task
    return task


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, payload: TaskUpdate):
    """
    Update a task's title and done status.

    - Returns the updated task.
    - Returns 404 if the id is unknown.
    - Returns 400 for an empty or invalid body (handled by validation).
    """
    if task_id not in tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )

    if not payload.title.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title must not be empty",
        )

    updated = Task(id=task_id, title=payload.title, done=payload.done)
    tasks[task_id] = updated
    return updated


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    """
    Delete a task by id.

    - Returns 204 on success (no body).
    - Returns 404 if the id is unknown.
    """
    if task_id not in tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    del tasks[task_id]
    return None


# ---------------------------------------------------------------------------
# Extra routes
# ---------------------------------------------------------------------------
@app.get("/stats")
def stats():
    """Return counts of total, completed and pending tasks."""
    total = len(tasks)
    completed = sum(1 for task in tasks.values() if task.done)
    pending = total - completed
    return {
        "total": total,
        "completed": completed,
        "pending": pending,
    }


@app.post("/reset")
def reset():
    """Reset the store back to the original seed tasks and restart ids at 1."""
    _load_seed_tasks()
    return {
        "message": "Tasks reset to the original starting state",
        "tasks": list(tasks.values()),
    }