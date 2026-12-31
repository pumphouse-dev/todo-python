# Specification: Today's Tasks Web Application

## Overview
This change replaces the static placeholder page with a small Python web application for tracking today's tasks. Users can view their tasks for today, add new tasks through an HTML form, and mark existing tasks as completed. All tasks and statuses are stored in memory for the duration of the server process.

## Stack
The application is implemented in Python 3.14 using the Flask microframework. Flask provides minimal overhead, built-in HTML form handling, Jinja2 templating with automatic HTML escaping, and a test client. In production, Gunicorn serves the WSGI application bound to `$PORT` inside a container based on `python:3.14-slim`. To ensure a single shared in-memory state across requests, Gunicorn runs with a single worker process. Dependencies are managed via `pip-tools`, maintaining direct dependencies in `requirements.in` and pinned lock dependencies in `requirements.txt`. Automated tests use `pytest`, and linting is performed with `ruff`.

## Behavior

### Task Model
Each task has an integer `id` that increments with each added task, a string `title` representing the task description, and a boolean `completed` flag that starts as `False`. Tasks are kept in an in-memory list inside the application.

### Pages and Endpoints

#### `GET /`
Renders an HTML page titled "Today's Tasks". If no tasks exist, the page displays a message indicating that there are no tasks for today yet. If tasks exist, the page renders a list showing each task's title and completion status. Completed tasks are visually distinguished, for example with strike-through text or a "Completed" badge. Uncompleted tasks include a button or form to mark the task as completed. The page also includes an HTML form with a text input field named `title` and a submit button to add a new task.

#### `POST /tasks`
Accepts form-encoded data (`application/x-www-form-urlencoded`) containing the `title` field. The title is stripped of leading and trailing whitespace. If valid, a new task is created with a unique ID and `completed` set to `False`, appended to the in-memory store, and the server responds with a `303 See Other` redirect to `/`.

#### `POST /tasks/<int:task_id>/complete`
Accepts a request to mark the task identified by `task_id` as completed. If found, the task's `completed` flag is updated to `True` and the server responds with a `303 See Other` redirect to `/`.

#### Health Check
`GET /` returns status `200 OK`, satisfying Pumphouse's health check requirement.

## Errors and Edge Cases
- Submitting an empty or whitespace-only `title` to `POST /tasks` returns HTTP 400 Bad Request with an explanatory error message and creates no task.
- Submitting a `title` exceeding 200 characters to `POST /tasks` returns HTTP 400 Bad Request and creates no task.
- Submitting `POST /tasks/<int:task_id>/complete` for an ID that does not exist returns HTTP 404 Not Found.
- Submitting `POST /tasks/<int:task_id>/complete` for a task that is already completed updates nothing and responds with a `303 See Other` redirect to `/`.
- Passing non-integer IDs to the completion route returns HTTP 404 Not Found.
- Any HTML or script tags present in a task title are escaped by Jinja2 during rendering, preventing cross-site scripting (XSS).
- Requests to undefined routes return HTTP 404 Not Found.
- Requests with unsupported HTTP methods return HTTP 405 Method Not Allowed.

## Verification Checklist
- `GET /` returns status 200 with an HTML document containing the heading "Today's Tasks", an empty state message when empty, and a form to add a task.
- Submitting a valid title through `POST /tasks` returns HTTP 303 redirecting to `/`, and the new task is visible in the list on the subsequent `GET /`.
- Submitting an empty or whitespace-only title to `POST /tasks` returns HTTP 400 and adds no task to the list.
- Submitting a title longer than 200 characters to `POST /tasks` returns HTTP 400 and adds no task to the list.
- Submitting `POST /tasks/<id>/complete` with a valid task ID returns HTTP 303 redirecting to `/`, and the task is displayed as completed on `GET /`.
- Submitting `POST /tasks/<id>/complete` for an already completed task returns HTTP 303 and keeps the task completed.
- Submitting `POST /tasks/<id>/complete` with a non-existent task ID returns HTTP 404.
- Task titles containing HTML special characters (`<`, `>`, `&`, `"`, `'`) are rendered safely without executing scripts or injecting HTML elements.
- The test suite executes with `pytest` and passes with all tests green.
- The linter executes with `ruff check .` without errors or warnings.
- The Docker image builds from `python:3.14-slim`, runs as user 10001, and responds to HTTP requests on `$PORT`.

## Concerns
- Concurrency and multiple workers: Storing state in memory means that multiple worker processes would each hold separate state. Gunicorn must be configured to run with a single worker process so that all requests interact with the same task list.
- Scope of completion: Marking a completed task again is treated as a safe, idempotent operation that redirects to `/`. Unmarking a completed task or deleting a task was excluded from the scope in the intent and is not supported.
- In-memory persistence: All tasks will be lost whenever the container restarts or crashes. This aligns with the intent assumptions.
