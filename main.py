from fastapi import FastAPI, HTTPException

tasks = [{"id":1, "title":"Brush teeth", "done":True},
         {"id":2, "title":"Take a shower", "done":False},
         {"id":3, "title":"Get dressed", "done":False}]

app = FastAPI()

@app.get("/")
async def root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}

@app.get("/tasks")
async def get_tasks():
    return tasks

@app.get("/tasks/{id}")
async def get_tasks(id: int):
    for task in tasks:
        if task["id"] == id:
            return task
    raise HTTPException(status_code=404, detail=f"Task 99 not found")

@app.get("/health")
async def health_check():
    return {"status": "ok"}