# Display creation date and time for each task

## Problem
The task list displays only the task description and completion status. Users cannot see when a task was created, making it difficult to track when items were added during the day or understand how long a task has been pending.

## Outcome
When a user adds a task, the application records the creation date and time. Each task in the list displays its creation timestamp alongside the task description, so users can see when each item was added. Completed tasks continue to display their creation timestamp.

## Assumptions
The creation date and time are captured automatically upon task creation and displayed in a clear, human-readable format. Task data remains stored in memory and resets when the server restarts.

## Out of Scope
- Manually entering or editing creation timestamps.
- Recording or displaying the completion date and time.
- User-configurable time zones or date format preferences.
- Sorting, filtering, or grouping tasks by creation date or time.
- Persistent storage across server restarts.

## Verification
- Add a new task using the web form and confirm that the item appears in the list with the current date and time.
- Mark an existing task as completed and confirm that its creation date and time remain visible.
- Run the test suite and confirm that all automated tests pass.
