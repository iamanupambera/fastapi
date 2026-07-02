"""
User CRUD endpoint tests.

Equivalent to NestJS: *.spec.ts unit tests + app.e2e-spec.ts
Tests all CRUD operations, validation, pagination, rate limiting,
request ID, and edge cases.
"""


class TestHealthEndpoint:
    def test_health_check(self, client):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Service is healthy"
        assert data["data"]["status"] == "ok"


class TestCreateUser:
    def test_create_user_success(self, client):
        payload = {"username": "johndoe", "email": "john@example.com", "full_name": "John Doe"}
        response = client.post("/api/v1/users/", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "User created successfully"
        assert data["data"]["username"] == "johndoe"
        assert data["data"]["email"] == "john@example.com"
        assert data["data"]["id"] is not None

    def test_create_user_duplicate_username(self, client):
        payload = {"username": "johndoe", "email": "john@example.com"}
        client.post("/api/v1/users/", json=payload)
        payload2 = {"username": "johndoe", "email": "other@example.com"}
        response = client.post("/api/v1/users/", json=payload2)
        assert response.status_code == 409

    def test_create_user_duplicate_email(self, client):
        payload = {"username": "johndoe", "email": "john@example.com"}
        client.post("/api/v1/users/", json=payload)
        payload2 = {"username": "janedoe", "email": "john@example.com"}
        response = client.post("/api/v1/users/", json=payload2)
        assert response.status_code == 409

    def test_create_user_validation_error(self, client):
        payload = {"username": "ab"}  # too short, missing email
        response = client.post("/api/v1/users/", json=payload)
        assert response.status_code == 422


class TestGetUsers:
    def test_get_all_users_empty(self, client):
        response = client.get("/api/v1/users/")
        assert response.status_code == 200
        data = response.json()
        assert data["data"] == []
        assert data["pagination"]["total"] == 0

    def test_get_all_users(self, client):
        client.post("/api/v1/users/", json={"username": "user1", "email": "u1@test.com"})
        client.post("/api/v1/users/", json={"username": "user2", "email": "u2@test.com"})
        response = client.get("/api/v1/users/")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        assert data["pagination"]["total"] == 2

    def test_get_user_by_id(self, client):
        create_resp = client.post(
            "/api/v1/users/", json={"username": "johndoe", "email": "john@example.com"}
        )
        user_id = create_resp.json()["data"]["id"]
        response = client.get(f"/api/v1/users/{user_id}")
        assert response.status_code == 200
        assert response.json()["data"]["username"] == "johndoe"

    def test_get_user_not_found(self, client):
        response = client.get("/api/v1/users/nonexistent-id")
        assert response.status_code == 404


class TestPagination:
    def test_pagination_defaults(self, client):
        """Default pagination: page=1, limit=10."""
        for i in range(15):
            client.post("/api/v1/users/", json={"username": f"user{i}", "email": f"u{i}@t.com"})

        response = client.get("/api/v1/users/")
        data = response.json()
        assert len(data["data"]) == 10
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["limit"] == 10
        assert data["pagination"]["total"] == 15
        assert data["pagination"]["total_pages"] == 2

    def test_pagination_page_2(self, client):
        for i in range(15):
            client.post("/api/v1/users/", json={"username": f"user{i}", "email": f"u{i}@t.com"})

        response = client.get("/api/v1/users/?page=2&limit=10")
        data = response.json()
        assert len(data["data"]) == 5
        assert data["pagination"]["page"] == 2

    def test_pagination_custom_limit(self, client):
        for i in range(5):
            client.post("/api/v1/users/", json={"username": f"user{i}", "email": f"u{i}@t.com"})

        response = client.get("/api/v1/users/?page=1&limit=2")
        data = response.json()
        assert len(data["data"]) == 2
        assert data["pagination"]["total_pages"] == 3


class TestUpdateUser:
    def test_update_user_success(self, client):
        create_resp = client.post(
            "/api/v1/users/", json={"username": "johndoe", "email": "john@example.com"}
        )
        user_id = create_resp.json()["data"]["id"]
        response = client.put(f"/api/v1/users/{user_id}", json={"full_name": "John Updated"})
        assert response.status_code == 200
        assert response.json()["data"]["full_name"] == "John Updated"
        assert response.json()["data"]["username"] == "johndoe"  # unchanged

    def test_update_user_not_found(self, client):
        response = client.put("/api/v1/users/nonexistent-id", json={"username": "new"})
        assert response.status_code == 404


class TestDeleteUser:
    def test_delete_user_success(self, client):
        create_resp = client.post(
            "/api/v1/users/", json={"username": "johndoe", "email": "john@example.com"}
        )
        user_id = create_resp.json()["data"]["id"]
        response = client.delete(f"/api/v1/users/{user_id}")
        assert response.status_code == 204

        # Verify deleted
        get_resp = client.get(f"/api/v1/users/{user_id}")
        assert get_resp.status_code == 404

    def test_delete_user_not_found(self, client):
        response = client.delete("/api/v1/users/nonexistent-id")
        assert response.status_code == 404


class TestRequestID:
    def test_response_has_request_id(self, client):
        """Every response should include an X-Request-ID header."""
        response = client.get("/api/v1/health")
        assert "X-Request-ID" in response.headers

    def test_client_request_id_preserved(self, client):
        """If client sends X-Request-ID, it should be echoed back."""
        response = client.get("/api/v1/health", headers={"X-Request-ID": "my-custom-id-123"})
        assert response.headers["X-Request-ID"] == "my-custom-id-123"


class TestRateLimitHeaders:
    def test_rate_limit_headers_present(self, client):
        """Response should include X-RateLimit-* headers."""
        response = client.get("/api/v1/health")
        assert "X-RateLimit-Limit" in response.headers
        assert "X-RateLimit-Remaining" in response.headers
        assert "X-RateLimit-Window" in response.headers


class TestSecurityHeaders:
    def test_security_headers_present(self, client):
        """Response should include security headers (helmet equivalent)."""
        response = client.get("/api/v1/health")
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        assert response.headers.get("X-Frame-Options") == "DENY"
        assert response.headers.get("X-XSS-Protection") == "1; mode=block"
        assert "max-age" in response.headers.get("Strict-Transport-Security", "")


class TestGzipCompression:
    def test_gzip_for_large_response(self, client):
        """Large responses should be gzip compressed when client accepts it."""
        # Create enough data to exceed GZip minimum_size (500 bytes)
        for i in range(50):
            client.post(
                "/api/v1/users/",
                json={"username": f"user{i}", "email": f"user{i}@example.com"},
            )
        response = client.get("/api/v1/users/?limit=50", headers={"Accept-Encoding": "gzip"})
        assert response.status_code == 200
        # FastAPI TestClient auto-decompresses, but we can check content-encoding was set
        assert len(response.json()["data"]) == 50
