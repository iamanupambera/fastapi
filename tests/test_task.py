"""
Task CRUD endpoint tests.

Tests all CRUD operations, validation, and pagination for the Task API.
"""


class TestHealthEndpoint:
    def test_health_check(self, client):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Service is healthy"
        assert data["data"]["status"] == "ok"


class TestCreateTask:
    def test_create_task_success(self, client):
        payload = {"title": "Test Task", "description": "This is a test task"}
        response = client.post("/api/v1/tasks/", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "Task created successfully"
        assert data["data"]["title"] == "Test Task"
        assert data["data"]["description"] == "This is a test task"
        assert data["data"]["id"] is not None

    def test_create_task_validation_error(self, client):
        # title is missing
        payload = {"description": "No title task"}
        response = client.post("/api/v1/tasks/", json=payload)
        assert response.status_code == 422


class TestGetTasks:
    def test_get_all_tasks_empty(self, client):
        response = client.get("/api/v1/tasks/")
        assert response.status_code == 200
        data = response.json()
        assert data["data"] == []
        assert data["pagination"]["total"] == 0

    def test_get_all_tasks(self, client):
        client.post("/api/v1/tasks/", json={"title": "Task 1", "description": "D1"})
        client.post("/api/v1/tasks/", json={"title": "Task 2", "description": "D2"})
        response = client.get("/api/v1/tasks/")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        assert data["pagination"]["total"] == 2

    def test_get_task_by_id(self, client):
        create_resp = client.post("/api/v1/tasks/", json={"title": "Task 1", "description": "D1"})
        task_id = create_resp.json()["data"]["id"]
        response = client.get(f"/api/v1/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["data"]["title"] == "Task 1"

    def test_get_task_not_found(self, client):
        response = client.get("/api/v1/tasks/nonexistent-id")
        assert response.status_code == 404


class TestPagination:
    def test_pagination_defaults(self, client):
        """Default pagination: page=1, limit=10."""
        for i in range(15):
            client.post("/api/v1/tasks/", json={"title": f"task{i}", "description": f"d{i}"})

        response = client.get("/api/v1/tasks/")
        data = response.json()
        assert len(data["data"]) == 10
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["limit"] == 10
        assert data["pagination"]["total"] == 15
        assert data["pagination"]["total_pages"] == 2

    def test_pagination_page_2(self, client):
        for i in range(15):
            client.post("/api/v1/tasks/", json={"title": f"task{i}", "description": f"d{i}"})

        response = client.get("/api/v1/tasks/?page=2&limit=10")
        data = response.json()
        assert len(data["data"]) == 5
        assert data["pagination"]["page"] == 2

    def test_pagination_custom_limit(self, client):
        for i in range(5):
            client.post("/api/v1/tasks/", json={"title": f"task{i}", "description": f"d{i}"})

        response = client.get("/api/v1/tasks/?page=1&limit=2")
        data = response.json()
        assert len(data["data"]) == 2
        assert data["pagination"]["total_pages"] == 3


class TestUpdateTask:
    def test_update_task_success(self, client):
        create_resp = client.post("/api/v1/tasks/", json={"title": "Task 1", "description": "D1"})
        task_id = create_resp.json()["data"]["id"]
        response = client.put(f"/api/v1/tasks/{task_id}", json={"description": "D1 Updated"})
        assert response.status_code == 200
        assert response.json()["data"]["description"] == "D1 Updated"
        assert response.json()["data"]["title"] == "Task 1"  # unchanged

    def test_update_task_not_found(self, client):
        response = client.put("/api/v1/tasks/nonexistent-id", json={"title": "new"})
        assert response.status_code == 404


class TestDeleteTask:
    def test_delete_task_success(self, client):
        create_resp = client.post("/api/v1/tasks/", json={"title": "Task 1", "description": "D1"})
        task_id = create_resp.json()["data"]["id"]
        response = client.delete(f"/api/v1/tasks/{task_id}")
        assert response.status_code == 204

        # Verify deleted
        get_resp = client.get(f"/api/v1/tasks/{task_id}")
        assert get_resp.status_code == 404

    def test_delete_task_not_found(self, client):
        response = client.delete("/api/v1/tasks/nonexistent-id")
        assert response.status_code == 404
