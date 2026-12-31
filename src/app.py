from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for


class TaskStore:
    def __init__(self):
        self._tasks = []
        self._next_id = 1

    def get_all(self):
        return list(self._tasks)

    def add(self, title):
        task = {
            "id": self._next_id,
            "title": title,
            "completed": False,
        }
        self._next_id += 1
        self._tasks.append(task)
        return task

    def find(self, task_id):
        for task in self._tasks:
            if task["id"] == task_id:
                return task
        return None

    def complete(self, task_id):
        task = self.find(task_id)
        if task is None:
            return None
        task["completed"] = True
        return task

    def clear(self):
        self._tasks.clear()
        self._next_id = 1


def create_app(task_store=None):
    template_dir = Path(__file__).resolve().parent / "templates"
    app = Flask(__name__, template_folder=str(template_dir))
    app.task_store = task_store if task_store is not None else TaskStore()

    @app.get("/")
    def index():
        tasks = app.task_store.get_all()
        return render_template("index.html", tasks=tasks)

    @app.post("/tasks")
    def add_task():
        title = request.form.get("title")
        if title is None:
            abort(400, description="Task title is required.")
        title = title.strip()
        if not title:
            abort(400, description="Task title cannot be empty.")
        if len(title) > 200:
            abort(400, description="Task title cannot exceed 200 characters.")

        app.task_store.add(title)
        return redirect(url_for("index"), code=303)

    @app.post("/tasks/<int:task_id>/complete")
    def complete_task(task_id):
        task = app.task_store.find(task_id)
        if task is None:
            abort(404, description="Task not found.")
        task["completed"] = True
        return redirect(url_for("index"), code=303)

    return app


app = create_app()
