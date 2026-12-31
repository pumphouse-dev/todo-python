# Working on todo-python

This is a new project. It serves one static page and has no language, framework, or database yet. The first change proposes them in its `spec.md`, and its code replaces the placeholder.

## Contract with Pumphouse

- `Dockerfile` builds one image that serves HTTP on `$PORT`. It runs as user 10001 with no added privileges.
- `pumphouse.yaml` names the `setup`, `lint`, `test`, and `build` commands and the `health` path.
- A project with dependencies commits a lockfile. The setup command and the `Dockerfile` both install exactly what it lists.
- `.github/workflows/` belongs to Pumphouse and cannot be changed here.

## Conventions

There are none yet. Add them here as the project grows.

## Known mistakes

None yet.
