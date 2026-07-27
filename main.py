from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi import status

class NewTask(BaseModel):
    title: str

tasks = [
    {"id": 1, "title": "Brush teeth", "done": True},
    {"id": 2, "title": "Take a shower", "done": False},
    {"id": 3, "title": "Get dressed", "done": False},
]

app = FastAPI()

def next_id():
    if not tasks:
        return 1
    return max(task["id"] for task in tasks) + 1

@app.post("/tasks", status_code=201)
async def create_task(task: NewTask):
    if task.title is None or task.title.strip() == "":
        raise HTTPException(status_code=400, detail="Task title cannot be empty")
    new_task = {"id": next_id(), "title": task.title, "done": False}
    tasks.append(new_task)
    return new_task

@app.get("/")
async def root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}

@app.get("/tasks")
async def get_tasks(done: bool | None = None, search: str | None = None):
    result = tasks
    if done is not None:
        result = [task for task in result if task["done"] == done]
    if search:
        result = [task for task in result if search.lower() in task["title"].lower()]
    return result

@app.get("/tasks/{id}")
async def get_tasks(id: int):
    for task in tasks:
        if task["id"] == id:
            return task
    raise HTTPException(status_code=404, detail=f"Task {id} not found")

@app.put("/tasks/{id}")
async def update_task(id: int, task: NewTask):
    for existing_task in tasks:
        if existing_task["id"] == id:
            if task.title is None or task.title.strip() == "":
                raise HTTPException(status_code=400, detail="Task title cannot be empty")
            existing_task["title"] = task.title
            return existing_task
    raise HTTPException(status_code=404, detail=f"Task {id} not found")

@app.delete("/tasks/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(id: int):
    for existing_task in tasks:
        if existing_task["id"] == id:
            tasks.remove(existing_task)
            return
    raise HTTPException(status_code=404, detail=f"Task {id} not found")

@app.get("/stats")
async def get_stats():
    total_tasks = len(tasks)
    completed_tasks = sum(1 for task in tasks if task["done"])
    pending_tasks = total_tasks - completed_tasks
    return {
        "total": total_tasks,
        "done": completed_tasks,
        "open": pending_tasks
    }

@app.post("/reset")
async def reset_tasks():
    tasks.clear()
    tasks.extend([
        {"id": 1, "title": "Brush teeth", "done": True},
        {"id": 2, "title": "Take a shower", "done": False},
        {"id": 3, "title": "Get dressed", "done": False},
    ])
    return tasks

@app.get("/health")
async def health_check():
    return {"status": "ok"}