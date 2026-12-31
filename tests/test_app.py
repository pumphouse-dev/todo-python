import pytest

from src.app import TaskStore, create_app


@pytest.fixture
def app():
    store = TaskStore()
    app = create_app(task_store=store)
    app.config.update({"TESTING": True})
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def test_index_empty_state(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.text
    assert "Today's Tasks" in html
    assert "No tasks for today yet." in html
    assert '<form action="/tasks" method="post"' in html
    assert 'name="title"' in html


def test_add_task_success(client):
    response = client.post("/tasks", data={"title": "Buy groceries"})
    assert response.status_code == 303
    assert response.headers["Location"] == "/"

    follow_response = client.get("/")
    assert follow_response.status_code == 200
    html = follow_response.text
    assert "Buy groceries" in html
    assert "No tasks for today yet." not in html
    assert "Complete" in html


def test_add_task_trims_whitespace(client):
    response = client.post("/tasks", data={"title": "   Write report   "})
    assert response.status_code == 303

    follow_response = client.get("/")
    assert follow_response.status_code == 200
    assert "Write report" in follow_response.text
    assert "   Write report   " not in follow_response.text


def test_add_task_empty_title_fails(client):
    response = client.post("/tasks", data={"title": ""})
    assert response.status_code == 400
    assert "cannot be empty" in response.text

    index = client.get("/")
    assert "No tasks for today yet." in index.text


def test_add_task_whitespace_only_fails(client):
    response = client.post("/tasks", data={"title": "   "})
    assert response.status_code == 400
    assert "cannot be empty" in response.text

    index = client.get("/")
    assert "No tasks for today yet." in index.text


def test_add_task_missing_title_field_fails(client):
    response = client.post("/tasks", data={})
    assert response.status_code == 400
    assert "required" in response.text


def test_add_task_exceeding_max_length_fails(client):
    long_title = "a" * 201
    response = client.post("/tasks", data={"title": long_title})
    assert response.status_code == 400
    assert "exceed 200 characters" in response.text

    index = client.get("/")
    assert "No tasks for today yet." in index.text


def test_add_task_at_max_length_succeeds(client):
    max_title = "a" * 200
    response = client.post("/tasks", data={"title": max_title})
    assert response.status_code == 303

    index = client.get("/")
    assert max_title in index.text


def test_complete_task_success(client):
    client.post("/tasks", data={"title": "Wash dishes"})
    response = client.post("/tasks/1/complete")
    assert response.status_code == 303
    assert response.headers["Location"] == "/"

    follow_response = client.get("/")
    assert follow_response.status_code == 200
    html = follow_response.text
    assert "Wash dishes" in html
    assert "Completed" in html
    # The complete button should no longer be present for this completed task
    assert '<button type="submit" class="btn btn-complete">Complete</button>' not in html


def test_complete_already_completed_task_is_idempotent(client):
    client.post("/tasks", data={"title": "Read a book"})
    client.post("/tasks/1/complete")

    # Mark complete a second time
    response = client.post("/tasks/1/complete")
    assert response.status_code == 303
    assert response.headers["Location"] == "/"

    index = client.get("/")
    assert "Read a book" in index.text
    assert "Completed" in index.text


def test_complete_nonexistent_task_returns_404(client):
    response = client.post("/tasks/999/complete")
    assert response.status_code == 404


def test_complete_non_integer_task_id_returns_404(client):
    response = client.post("/tasks/abc/complete")
    assert response.status_code == 404


def test_xss_escaping(client):
    script_payload = "<script>alert('xss')</script>"
    client.post("/tasks", data={"title": script_payload})

    index = client.get("/")
    assert index.status_code == 200
    html = index.text
    # Script tag must be escaped and never unescaped in raw form
    assert "<script>alert('xss')</script>" not in html
    assert "&lt;script&gt;alert(&#39;xss&#39;)&lt;/script&gt;" in html or \
           "&lt;script&gt;alert('xss')&lt;/script&gt;" in html or \
           "&lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;" in html


def test_undefined_route_returns_404(client):
    response = client.get("/nonexistent")
    assert response.status_code == 404


def test_unsupported_methods_return_405(client):
    # GET on POST-only endpoints
    assert client.get("/tasks").status_code == 405
    assert client.get("/tasks/1/complete").status_code == 405

    # DELETE / PUT on POST-only endpoints
    assert client.delete("/tasks").status_code == 405
    assert client.put("/tasks/1/complete").status_code == 405


def test_multiple_tasks_order_and_ids(client, app):
    client.post("/tasks", data={"title": "First"})
    client.post("/tasks", data={"title": "Second"})
    client.post("/tasks", data={"title": "Third"})

    tasks = app.task_store.get_all()
    assert len(tasks) == 3
    assert [t["id"] for t in tasks] == [1, 2, 3]
    assert [t["title"] for t in tasks] == ["First", "Second", "Third"]
    assert all(not t["completed"] for t in tasks)

    client.post("/tasks/2/complete")
    tasks = app.task_store.get_all()
    assert tasks[0]["completed"] is False
    assert tasks[1]["completed"] is True
    assert tasks[2]["completed"] is False
