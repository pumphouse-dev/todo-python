# Drag and drop task reordering

## Problem
Tasks are currently displayed only in the order they were created. Users cannot rearrange their tasks to reflect changes in priority or plan their day in a different order.

## Outcome
Users can reorder tasks in the list by dragging an item and dropping it into a new position. The list updates immediately to reflect the new order, and the custom order is preserved when the user refreshes the page during the current session.

## Assumptions
Task order is retained in memory for the duration of the server session and will reset when the server restarts.

## Out of Scope
- Persistent storage across application restarts.
- Automatic sorting by task attributes like completion status or creation time.
- Moving tasks between different lists or categories.

## Verification
- Add multiple tasks to the task list.
- Drag a task to a different position in the list and drop it.
- Verify that the task moves to the new position in the list.
- Refresh the browser page and verify that the reordered position is preserved.
- Run the test suite and confirm that all automated tests pass.
