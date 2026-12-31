# Specification: Drag and Drop Task Reordering

## Overview
This change adds drag and drop reordering for tasks in the web application. Users can rearrange tasks in the list by dragging an item to a new position. The UI immediately reflects the new order, and the order is persisted in the in-memory task store via an asynchronous request so that refreshing the page retains the custom order.

## Behavior

### User Interface
- Each task item in the task list contains a visible drag handle icon and allows drag and drop interaction.
- Clicking and dragging a task item or its handle initiates a drag operation, during which the dragged item is visually distinguished, for example with reduced opacity.
- Dragging an item over other task items provides clear visual feedback indicating the prospective drop position, such as an insertion line or highlight on the target item.
- Dropping the dragged item moves it to the target position in the list DOM immediately.
- Interactive elements within task items, such as the Complete button, retain their standard click behavior and do not inadvertently trigger a drag operation.
- Reordering applies to all tasks regardless of whether they are active or completed.
- When a task is successfully dropped into a new position, the browser issues a `POST` request to `/tasks/reorder` with the updated list of task IDs in JSON format.
- If the server request fails or returns an error status, the user is notified or the page reloads to restore the server-side task order.

### Application and Endpoints

#### Task Store Reordering
- The in-memory `TaskStore` provides a `reorder(task_ids)` method that re-sequences its internal task list according to the specified sequence of task IDs.
- Adding a new task via `POST /tasks` appends the new task to the end of the currently ordered list.
- Marking a task completed via `POST /tasks/<id>/complete` updates the completion status in place without altering the task's position in the ordered list.

#### `POST /tasks/reorder`
- Accepts a JSON request body with `Content-Type: application/json` containing a `task_ids` array of integers representing the desired task order, for example: `{"task_ids": [3, 1, 2]}`.
- Validates that `task_ids` is a list of integers that forms an exact permutation of the IDs currently held in the task store.
- On valid input, reorders the in-memory task store to match the given sequence and returns HTTP `200 OK` with JSON `{"status": "ok"}`.
- If the store has no tasks, receiving `{"task_ids": []}` is valid and returns HTTP `200 OK`.

#### `GET /`
- Renders tasks in the sequence defined by the in-memory task store, preserving any custom order applied through previous reordering actions.

## Errors and Edge Cases
- Submitting a request to `POST /tasks/reorder` without a JSON content type or with malformed JSON returns HTTP 400 Bad Request.
- Submitting a JSON payload to `POST /tasks/reorder` that lacks the `task_ids` field or where `task_ids` is not a list returns HTTP 400 Bad Request.
- Submitting a `task_ids` list containing non-integer values returns HTTP 400 Bad Request.
- Submitting a `task_ids` list containing duplicate IDs returns HTTP 400 Bad Request.
- Submitting a `task_ids` list that omits existing task IDs or includes IDs not found in the store returns HTTP 400 Bad Request.
- Submitting an empty `task_ids` list when tasks exist in the store returns HTTP 400 Bad Request.
- Submitting `POST /tasks/reorder` with the same order as current returns HTTP 200 OK as a no-op.
- Reordering a list containing only one task returns HTTP 200 OK without errors.
- Sending requests to `/tasks/reorder` using HTTP methods other than `POST` (such as `GET`, `PUT`, `DELETE`) returns HTTP 405 Method Not Allowed.
- Dropping an item back into its original position or canceling a drag operation (such as pressing Escape or dropping outside the list) results in no change to the DOM and sends no request to the server.

## Verification Checklist
- In the browser, task items render with a drag handle and support drag and drop reordering.
- Dragging an item over other list items displays visual placement feedback.
- Dropping an item in a new position updates the list order in the DOM immediately.
- Dropping an item sends a `POST /tasks/reorder` request containing the full sequence of task IDs as JSON.
- Reloading the page after a successful reorder displays tasks in the new custom order.
- Adding a new task preserves existing custom ordering and places the new task at the end of the list.
- Marking an existing task as completed preserves the custom task order.
- Both completed and incomplete tasks can be reordered relative to each other.
- Clicking the Complete button completes the task and does not trigger drag reordering.
- `POST /tasks/reorder` with a valid permutation of task IDs returns HTTP 200 OK with `{"status": "ok"}`.
- `POST /tasks/reorder` with non-JSON body returns HTTP 400 Bad Request.
- `POST /tasks/reorder` with missing `task_ids` or invalid types returns HTTP 400 Bad Request.
- `POST /tasks/reorder` with duplicate task IDs returns HTTP 400 Bad Request.
- `POST /tasks/reorder` with unknown or missing task IDs returns HTTP 400 Bad Request.
- `POST /tasks/reorder` with an empty list when tasks exist returns HTTP 400 Bad Request.
- `POST /tasks/reorder` with an empty list when no tasks exist returns HTTP 200 OK.
- Unsupported HTTP methods on `/tasks/reorder` return HTTP 405 Method Not Allowed.
- Automated tests covering backend validation, store reordering, and HTTP endpoint behavior pass with pytest.
- Linter checks pass without errors.

## Concerns
- Browser compatibility and touch devices: The HTML5 Drag and Drop API is natively supported on desktop browsers without external dependencies. On mobile touchscreens, native HTML5 drag events are not triggered by touch gestures. Vanilla JavaScript touch event handlers or standard HTML5 DnD will be used without adding large external libraries, with desktop HTML5 DnD as the primary implementation.
- Concurrent modification conflict: Requiring `task_ids` to be an exact permutation of existing IDs prevents silent drops or duplication of tasks, but causes requests to be rejected with HTTP 400 if another tab added or modified tasks in parallel. This is assumed to be appropriate for a single-user in-memory application session.
- Client failure handling: If the network request fails following a drop, the client should notify the user or refresh the page so the interface stays synchronized with server state.
