"""API tests that do not require external API keys."""
from fastapi.testclient import TestClient

from app.main import app
from app.storage import clear_history

client = TestClient(app)


def setup_function():
    clear_history()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_rejects_unsupported_realm():
    response = client.post(
        "/generate-quest",
        json={"realm": "Somewhere Unknown", "challenge_tier": 2},
    )
    assert response.status_code == 422


def test_rejects_tier_outside_range():
    response = client.post(
        "/generate-quest",
        json={"realm": "Enchanted Forest", "challenge_tier": 6},
    )
    assert response.status_code == 422


def test_rejects_empty_realm():
    response = client.post(
        "/generate-quest",
        json={"realm": "  ", "challenge_tier": 2},
    )
    assert response.status_code == 422


def test_history_starts_empty():
    response = client.get("/last-quests")
    assert response.status_code == 200
    assert response.json() == {"quests": [], "count": 0}
