"""Mocked Gemini generation tests; no real API key or network required."""
import json
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from app import generator
from app.generator import QuestGenerationError

def valid_payload():
    return {"title": "The Whispering Grove", "difficulty": "Intermediate",
            "story": "A blight spreads beneath the ancient trees.",
            "main_objective": "Restore the grove's heartstone.",
            "tasks": ["Find the root shrine", "Cleanse the heartstone"],
            "characters": ["Elder Rowan"], "challenges": ["Corrupted vines"],
            "magical_elements": ["Heartstone"], "rewards": ["A druidic charm"],
            "completion_criteria": "The heartstone shines again.",
            "image_search_query": "misty enchanted forest ancient glowing tree"}

def test_generate_quest_uses_mocked_gemini(monkeypatch):
    client = Mock(models=Mock(generate_content=Mock(
        return_value=SimpleNamespace(text=json.dumps(valid_payload())))))
    monkeypatch.setattr(generator.settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(generator.settings, "gemini_model", "gemini-test")
    monkeypatch.setattr(generator.genai, "Client", Mock(return_value=client))
    monkeypatch.setattr(generator, "get_last_quests", lambda: [])
    quest = generator.generate_quest("Enchanted Forest", 3)
    assert quest.title == "The Whispering Grove"
    assert quest.realm == "Enchanted Forest"
    assert quest.challenge_tier == 3
    client.models.generate_content.assert_called_once()

def test_generate_quest_requires_api_key(monkeypatch):
    monkeypatch.setattr(generator.settings, "gemini_api_key", "")
    with pytest.raises(QuestGenerationError, match="GEMINI_API_KEY"):
        generator.generate_quest("Enchanted Forest", 2)

@pytest.mark.parametrize("text", ["", "not-json", '{"title":"incomplete"}'])
def test_generate_quest_rejects_bad_model_output(monkeypatch, text):
    client = Mock(models=Mock(generate_content=Mock(return_value=SimpleNamespace(text=text))))
    monkeypatch.setattr(generator.settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(generator.genai, "Client", Mock(return_value=client))
    monkeypatch.setattr(generator, "get_last_quests", lambda: [])
    with pytest.raises(QuestGenerationError):
        generator.generate_quest("Enchanted Forest", 2)
