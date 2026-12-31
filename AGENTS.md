# Working on todo-python

This project is a Python web application for tracking today's tasks using Flask and Gunicorn.

## Contract with Pumphouse

- `Dockerfile` builds one image that serves HTTP on `$PORT`. It runs as user 10001 with no added privileges.
- `pumphouse.yaml` names the `setup`, `lint`, `test`, and `build` commands and the `health` path.
- A project with dependencies commits a lockfile. The setup command and the `Dockerfile` both install exactly what it lists.
- `.github/workflows/` belongs to Pumphouse and cannot be changed here.

## Conventions

- Dependencies are declared in `requirements.in` and pinned with hashes in `requirements.txt`.
- Generate or update `requirements.txt` using `pip-compile --generate-hashes requirements.in -o requirements.txt`.
- The setup command creates a virtual environment in `.venv` and installs dependencies with `.venv/bin/pip install --require-hashes -r requirements.txt`.
- Run tests with `.venv/bin/python3 -m pytest` so that the project root is included in `sys.path`.
- Run linter with `.venv/bin/ruff check .`.
- In-memory tasks reset when the server restarts, and Gunicorn must run with a single worker (`-w 1`) to share state across requests.

## Known mistakes

- Running `.venv/bin/pytest` directly without root in `sys.path` fails with `ModuleNotFoundError: No module named 'src'`. Use `.venv/bin/python3 -m pytest` instead.
