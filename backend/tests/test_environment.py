from django.test import Client


def test_django_health_endpoint():
    client = Client()
    response = client.get("/api/v1/health/")
    assert response.status_code == 200
    assert response.json() == {
        "success": True,
        "data": {"status": "ok", "service": "ocfs-backend"},
    }
    assert "X-Request-ID" in response.headers


def test_openapi_schema_endpoint():
    client = Client()
    response = client.get("/api/v1/schema/")
    assert response.status_code == 200
