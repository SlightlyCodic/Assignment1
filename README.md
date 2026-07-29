# Task API

This project is a small FastAPI application for managing a simple in-memory task list. It supports creating, reading, updating, deleting, and health-checking tasks through REST endpoints.

## Install and run

Run the app with a single command:

```bash
uv run fastapi dev
```

The API will be available at:

- http://127.0.0.1:8000/docs for Swagger UI

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | / | Returns API metadata |
| GET | /tasks | Lists all tasks |
| GET | /tasks/{id} | Retrieves a task by ID |
| POST | /tasks | Creates a new task |
| PUT | /tasks/{id} | Updates an existing task |
| DELETE | /tasks/{id} | Deletes a task by ID |
| GET | /health | Returns API health status |

## Example request

```bash
curl -i http://127.0.0.1:8000/health
```

Sample output:

```text
HTTP/1.1 200 OK
date: Mon, 27 Jul 2026 11:21:03 GMT
server: uvicorn
content-length: 15
content-type: application/json

{"status":"ok"}
```

## Swagger UI screenshot

![Swagger UI screenshot](docs/file.jpe)

## The mortality experiment
After creating several new tasks and restarting the FastAPI server, the newly created tasks disappeared and only the original three tasks remained. This happened because the tasks are stored in an in-memory Python list, so the data is lost when the application stops or restarts.

## AI vs me
What did the AI do better- It created the three different data models each for Task, TaskCreate and TaskUpdate, Better Status code usage, detailed.

What did it get wrong or quietly ignore from your prompt?- Nothing really all i could see is all the features are implemented as i asked for in the prompt

What did it get wrong or quietly ignore from your prompt? - Nothing, I used a high capable model with high effort for this prompt.
