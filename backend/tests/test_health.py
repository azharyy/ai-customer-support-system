from fastapi.testclient import TestClient

from ai_customer_support_system.main import app


def test_health_check_returns_ok() -> None:
    """
    Verify that the health endpoint works.

    This test does not call OpenAI or Groq.
    Unit tests should avoid external APIs unless the test is explicitly marked
    as an integration test.
    """

    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"