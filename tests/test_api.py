"""API tests that do not require external API keys."""
from fastapi.testclient import TestClient
from app.main import app
from app.schemas import Quest
from app.storage import clear_history

client = TestClient(app)

def make_quest(number: int = 1) -> Quest:
    return Quest(title=f"Quest {number}", realm="Enchanted Forest",
        challenge_tier=2, difficulty="Easy", story="A short story.",
        main_objective="Find the lost key.", tasks=["Find a clue", "Return the key"],
        characters=["The keeper"], challenges=["A locked gate"],
        magical_elements=["A glowing key"], rewards=["A silver coin"],
        completion_criteria="Return the key to the keeper.",
        image_search_query="enchanted forest fantasy landscape")

def setup_function():
    clear_history()

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_rejects_unsupported_realm():
    response = client.post("/generate-quest", json={"realm": "Somewhere Unknown", "challenge_tier": 2})
    assert response.status_code == 422

def test_rejects_tier_outside_range():
    for tier in (0, 6):
        response = client.post("/generate-quest", json={"realm": "Enchanted Forest", "challenge_tier": tier})
        assert response.status_code == 422

def test_rejects_empty_realm():
    response = client.post("/generate-quest", json={"realm": "  ", "challenge_tier": 2})
    assert response.status_code == 422

def test_history_starts_empty():
    response = client.get("/last-quests")
    assert response.status_code == 200
    assert response.json() == {"quests": [], "count": 0}

def test_generation_succeeds_when_image_service_raises(monkeypatch):
    from app import main
    monkeypatch.setattr(main, "generate_quest", lambda realm, tier: make_quest())
    monkeypatch.setattr(main, "find_realm_image", lambda query: (_ for _ in ()).throw(OSError("cache unavailable")))
    response = client.post("/generate-quest", json={"realm": "Enchanted Forest", "challenge_tier": 2})
    assert response.status_code == 200
    assert response.json()["quest"]["title"] == "Quest 1"
    assert response.json()["image"] is None
    assert client.get("/last-quests").json()["count"] == 1

def test_last_five_history_endpoint_returns_newest_first(monkeypatch):
    from app import main
    monkeypatch.setattr(main, "generate_quest", lambda realm, tier: make_quest(len(main.get_last_quests()) + 1))
    monkeypatch.setattr(main, "find_realm_image", lambda query: None)
    for _ in range(7):
        assert client.post("/generate-quest", json={"realm": "Enchanted Forest", "challenge_tier": 2}).status_code == 200
    body = client.get("/last-quests").json()
    assert body["count"] == 5
    assert [quest["title"] for quest in body["quests"]] == ["Quest 7", "Quest 6", "Quest 5", "Quest 4", "Quest 3"]
