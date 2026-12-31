# Today's tasks web application

## Problem
The project currently serves a static placeholder page. Users cannot view, add, or complete tasks for today.

## Outcome
Replace the placeholder with a small web application that displays a list of today's tasks, allows users to mark tasks as completed, and provides an input form to add new tasks. When a user enters and submits a task, it appears in the list. When a user marks a task as completed, the application updates its status in the list. Tasks and their completion status remain available in memory while the application runs. The application includes automated tests to verify viewing, adding, and completing tasks.

## Assumptions
Tasks and their completion states are kept in memory during the running application session and will reset when the server restarts.

## Out of Scope
- Persistent storage or database management across application restarts.
- Editing task descriptions or deleting tasks.
- Multiple user accounts, authentication, or private task lists.
- Additional task attributes such as due dates, priorities, categories, or notes.

## Verification
- Open the application in a browser and verify that the page displays today's task list and a form to add a task.
- Enter a task in the form and submit it, confirming that the new task appears in the list.
- Mark an existing task as completed and confirm that the task is shown as completed.
- Run the test suite and confirm that all automated tests pass.
