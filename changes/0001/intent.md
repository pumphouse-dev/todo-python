# Intent: Today's Tasks Web Application

## Problem
The project currently serves a static placeholder page. Users cannot view or track tasks for today.

## Outcome
Replace the placeholder with a simple web application that displays a list of today's tasks and provides an input form to add new tasks. When a user submits a task through the form, it appears in the list. Tasks remain available in memory during the application session. The application includes automated tests to verify task viewing and creation.

## Assumptions
Tasks are kept in memory for the current running application session and will reset if the server restarts.

## Out of Scope
- Persistent storage or database management across application restarts.
- Marking tasks as completed, editing tasks, or deleting tasks.
- Multiple user accounts, authentication, or private task lists.
- Additional task attributes such as due times, priorities, categories, or notes.

## Verification
- Open the application in a browser and observe a list for today's tasks along with a form to enter a new task.
- Submit a new task using the form and confirm that the task is added to the displayed list.
- Run the project's test suite and confirm that all automated tests pass.
