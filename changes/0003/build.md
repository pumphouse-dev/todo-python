# Build Plan: Drag and Drop Task Reordering

## Files
- `src/app.py`: implements the `reorder` method on `TaskStore` and the `POST /tasks/reorder` endpoint with JSON payload validation.
- `src/templates/index.html`: adds drag handles, draggable attributes, drag state styling, and client-side JavaScript to manage drag-and-drop reordering and asynchronous server synchronization.
- `tests/test_app.py`: adds automated test cases for task store reordering, reorder endpoint validation, edge cases, order persistence across requests, and drag UI elements.

## Order of Work

### 1. Task Store Reordering and API Endpoint
Implement the `reorder(task_ids)` method on `TaskStore` in `src/app.py` to resequence tasks matching the provided list of task IDs. Implement the `POST /tasks/reorder` route in `src/app.py` to handle JSON requests, validating that the body is valid JSON with `Content-Type: application/json`, contains the `task_ids` key, has a list of integers, and forms an exact permutation of existing task IDs in the store. Handle edge cases by returning HTTP 200 for an empty list when no tasks exist, and returning HTTP 400 for non-JSON requests, missing fields, non-integer items, duplicate IDs, missing IDs, unknown IDs, or an empty list when tasks exist.
Test: Run `.venv/bin/python3 -m pytest tests/test_app.py -k test_reorder` to verify that valid permutations succeed, invalid inputs return HTTP 400, and unsupported HTTP methods return HTTP 405.

### 2. User Interface and Drag-and-Drop Interaction
Update `src/templates/index.html` to add a visible drag handle and `draggable="true"` to each task item. Add CSS styling for the drag handle cursor, dragging state opacity, and drop target indicators. Implement client-side JavaScript using the HTML5 Drag and Drop API to manage drag start, drag over, drop, and drag end events while ensuring buttons inside task items do not trigger drag operations. When dropped in a new position, rearrange the DOM items and send a `POST` request with the new task ID sequence to `/tasks/reorder` via `fetch`, reloading the page to restore server state if the request fails.
Test: Verify through pytest that `GET /` renders task items with drag handle elements and draggable attributes, and test drag-and-drop reordering and network persistence interactively in a browser.

### 3. Automated Test Suite Expansion
Add comprehensive test cases in `tests/test_app.py` covering: reordering tasks with a valid permutation, preserving order on subsequent `GET /` requests, appending newly created tasks to the end of the reordered list, updating completion status without altering custom order, reordering mixed completed and active tasks, single-task reordering, empty-store reordering, no-op reordering, validation failures for malformed or missing JSON, non-integer elements, duplicate IDs, missing IDs, unknown IDs, empty list when tasks exist, and method restrictions on `/tasks/reorder`.
Test: Run `.venv/bin/python3 -m pytest` and confirm that all test cases pass.

### 4. Code Quality and Formatting
Run the Ruff linter across the project to ensure that all changes adhere to formatting and style rules.
Test: Run `.venv/bin/ruff check .` and confirm that no lint errors or warnings are reported.

## Risks
- DOM and server state desynchronization: If a drag-and-drop operation reorders tasks in the browser DOM but the asynchronous `POST /tasks/reorder` request fails due to a network disruption or error response, the displayed order would diverge from the server. The client-side script mitigates this by catching fetch errors and non-OK responses, then reloading the page to restore the canonical server task order.
- Accidental drag initiation on interactive elements: Clicking the Complete button inside a task item could inadvertently initiate a drag operation instead of submitting the form. This is mitigated by ensuring button clicks do not initiate drags, either by attaching drag handlers specifically to the drag handle icon or setting `draggable="false"` on child interactive elements.
- Concurrent modification conflict: If tasks are added or completed in a different session while a user is dragging, the submitted permutation will not match the current store ID set, resulting in an HTTP 400 rejection. This strict check prevents silent task loss or duplication, and the subsequent page reload will synchronize the interface with the latest server state.
