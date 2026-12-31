# Specification: Display Creation Date and Time for Each Task

## Overview
This change enhances the task tracking application to record and display the creation date and time for every task. When a task is added, the application records a creation timestamp. The task list displays the formatted date and time next to each task description, for both active and completed tasks.

## Behavior

### Task Model
Each task in `TaskStore` includes a `created_at` field storing the creation timestamp as a timezone-aware UTC `datetime` object (`datetime.now(timezone.utc)`). To support testing, `TaskStore.add` accepts an optional `created_at` parameter that defaults to the current UTC time when not specified. The existing task fields (`id`, `title`, and `completed`) remain unchanged.

### Date and Time Formatting
Each task's creation date and time is formatted for display as `YYYY-MM-DD HH:MM UTC` (for example, `2025-05-18 14:30 UTC`). Hours and minutes use 24-hour time with leading zeros. In the HTML markup, the timestamp is rendered using a semantic `<time>` element with the class `task-created-at` and an ISO 8601 formatted string in its `datetime` attribute (for example, `<time class="task-created-at" datetime="2025-05-18T14:30:00Z">2025-05-18 14:30 UTC</time>`).

### User Interface and Rendering
In the task list (`GET /`), each task item displays its title and its creation timestamp.
The timestamp is rendered within the task item, styled with a subdued text color (`#6b7280`) and a smaller font size (`0.85rem`) so that it is clearly associated with the task without distracting from the title.
For incomplete tasks, the title and creation timestamp are displayed alongside the "Complete" action button.
For completed tasks, the creation timestamp remains visible alongside the struck-through title and the "Completed" badge.
When no tasks exist, the empty state message ("No tasks for today yet.") is displayed without any timestamps.

### Pages and Endpoints

#### `GET /`
Renders the task list. Each task in the list includes its `title`, `created_at` timestamp formatted in UTC, and `completed` status. The page title and "Add Task" form remain unchanged.

#### `POST /tasks`
Accepts `application/x-www-form-urlencoded` form data containing `title`. When a valid title is received, the application captures the current UTC timestamp, creates the task with `completed=False` and `created_at` set to the timestamp, appends it to the store, and redirects to `/` with HTTP status `303 See Other`.

#### `POST /tasks/<int:task_id>/complete`
Finds the task by `task_id` and sets `completed=True`. The `created_at` timestamp of the task is left unchanged. The server redirects to `/` with HTTP status `303 See Other`.

## Errors and Edge Cases
- Submitting an empty or whitespace-only title to `POST /tasks` returns HTTP 400 Bad Request, creates no task, and records no timestamp.
- Submitting a title longer than 200 characters to `POST /tasks` returns HTTP 400 Bad Request, creates no task, and records no timestamp.
- Submitting a request to `POST /tasks` with a missing `title` field returns HTTP 400 Bad Request.
- Submitting `POST /tasks/<int:task_id>/complete` for a nonexistent ID returns HTTP 404 Not Found.
- Submitting `POST /tasks/<int:task_id>/complete` for an already completed task returns HTTP 303 redirecting to `/` and leaves the existing `created_at` timestamp unchanged.
- Submitting a non-integer ID to `POST /tasks/<int:task_id>/complete` returns HTTP 404 Not Found.
- Timestamps with single-digit months, days, hours, or minutes are formatted with leading zeros (for example, `2025-01-05 08:04 UTC`).
- Task titles containing HTML or script tags continue to be safely escaped by Jinja2, preventing cross-site scripting (XSS), and do not interfere with the timestamp display.

## Verification Checklist
- Adding a task via `POST /tasks` records a UTC timestamp on the task.
- `GET /` displays the creation date and time for each task in the format `YYYY-MM-DD HH:MM UTC`.
- The HTML representation of each task includes a `<time class="task-created-at" datetime="...">` element with a valid ISO 8601 string.
- Marking an existing task as completed preserves its original creation date and time on `GET /`.
- Empty state behavior is preserved when no tasks are present.
- Invalid task submissions (empty, whitespace, missing title, exceeding 200 characters) return HTTP 400 and create no task.
- Marking a nonexistent task as completed returns HTTP 404.
- Marking an already completed task is idempotent and preserves the creation timestamp.
- The test suite executes with `.venv/bin/python3 -m pytest` and all tests pass, including tests for timestamp recording and display.
- Linting with `.venv/bin/ruff check .` reports no errors.

## Concerns
- Timezone representation: Because user-configurable time zones are explicitly out of scope, UTC was chosen as the standard display timezone. Formatting with an explicit `UTC` suffix (for example, `YYYY-MM-DD HH:MM UTC`) prevents ambiguity regarding whether the time is local or UTC.
- Deterministic automated tests: Generating timestamps with the system clock can introduce race conditions into tests. Allowing `TaskStore.add` to accept an optional `created_at` timestamp enables tests to verify formatted output deterministically without mocking or timing dependencies.
