# Build Plan: Display Creation Date and Time for Each Task

## Files
- `src/app.py`: updates the task store to record timezone-aware UTC creation timestamps for each task and supports setting an optional timestamp.
- `src/templates/index.html`: renders the creation timestamp within a semantic `<time>` element with ISO 8601 attribute formatting, UTC display formatting, and subdued styling for active and completed tasks.
- `tests/test_app.py`: adds tests for task timestamp recording, formatting in HTML output, zero-padding of date and time values, and timestamp preservation on completion.

## Order of Work

### 1. Task Store Timestamp Support
Update `TaskStore.add` in `src/app.py` to record a `created_at` field set to `datetime.now(timezone.utc)` by default, while accepting an optional `created_at` datetime argument for testing. Ensure the `add_task` route creates tasks using the updated store method.
Test: Run a test in pytest verifying that a newly added task in `TaskStore` includes a timezone-aware UTC datetime for `created_at`, and that passing an explicit datetime to `add` records that exact value.

### 2. Template Rendering and Styling
Update `src/templates/index.html` to display the creation timestamp inside a semantic `<time class="task-created-at" datetime="...">` element with ISO 8601 formatted datetime attribute and `YYYY-MM-DD HH:MM UTC` text. Add CSS rules for `.task-created-at` setting text color to `#6b7280` and font size to `0.85rem`. Ensure the timestamp appears for both active and completed tasks without disturbing the empty state.
Test: Render the index route using the test client with pre-populated tasks having specific timestamps and verify that the output HTML includes the `<time>` elements with correct classes, ISO datetime attributes, and UTC formatted strings.

### 3. Comprehensive Test Coverage
Add test cases to `tests/test_app.py` to cover all new behaviors and edge cases described in the specification. This includes checking that adding a task via `POST /tasks` sets a UTC creation timestamp, `GET /` displays the creation timestamp formatted as `YYYY-MM-DD HH:MM UTC`, timestamps with single-digit values are zero-padded, marking a task complete retains the original creation timestamp, and existing validation rules and empty states continue to function properly.
Test: Run `.venv/bin/python3 -m pytest` and confirm that all new and existing tests pass.

### 4. Code Quality and Linting
Run Ruff over the codebase to ensure code style and lint standards are satisfied.
Test: Run `.venv/bin/ruff check .` and confirm that no linting errors are detected.

## Risks
- Timezone ambiguity or naive datetime issues: Using naive datetime objects could result in inaccurate conversions or inconsistent formatting; creating and formatting all timestamps explicitly with `timezone.utc` ensures consistency.
- Flaky tests due to clock progression: Relying on real-time clock advancement in automated tests can produce brittle assertions; accepting an optional `created_at` in `TaskStore.add` allows tests to use fixed datetimes for deterministic assertions.
- Layout wrapping on mobile screens: Long task descriptions paired with timestamp tags could cause unexpected wrapping; maintaining flex layout styling prevents visual disruption across various screen sizes.
