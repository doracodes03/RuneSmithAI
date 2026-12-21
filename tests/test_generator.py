"""Mocked Gemini generation tests; no real API key or network required."""
import json
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from app import generator
from app.generator import QuestGenerationError
from app.prompts import IMAGE_QUERY_PROMPT
from app.schemas import Quest

def valid_payload():
    return {
        "title": "The Whispering Grove",
        "realm": "Enchanted Forest",
        "challenge_tier": 3,
        "difficulty": "Intermediate",
        "story": "A silver blight crawls beneath the ancient trees, silencing the grove's spirit bells.",
        "main_objective": "Restore the grove's heartstone so the forest spirits can guide lost travelers again.",
        "tasks": [
            {"title": "Find the root shrine", "description": "Follow silver sap to the buried shrine.",
             "action": "Track the glowing sap beneath the elder roots.", "icon": "👣"},
            {"title": "Question the keeper", "description": "The keeper remembers the first warning.",
             "action": "Earn the keeper's trust and learn the cleansing verse.", "icon": "🗣️"},
            {"title": "Cleanse the heartstone", "description": "The blight gathers around the stone.",
             "action": "Speak the verse while removing the silver thorn.", "icon": "✨"},
        ],
        "characters": [
            {"name": "Elder Rowan", "personality": "Patient but wary", "role": "Grove keeper",
             "description": "A moss-cloaked herbalist who tends the root shrine.", "icon": "🧙",
             "affiliation": "Whispering Grove"},
            {"name": "Talla Quickstep", "personality": "Bold and curious", "role": "Scout",
             "description": "An agile woodland scout who can read the forest trails.", "icon": "🏹"},
        ],
        "challenges": [
            {"name": "Silver thorn maze", "description": "Blighted roots twist across the path.",
             "threat": "Touching a thorn drains the traveler's strength.", "icon": "🌿"},
            {"name": "Hollow echo", "description": "False voices imitate the keeper.",
             "threat": "Following an echo leads deeper underground.", "icon": "🌫️"},
        ],
        "magical_elements": [
            {"name": "Heartstone", "description": "A seed-shaped gem that holds the grove's song.", "icon": "💎"},
            {"name": "Spirit bells", "description": "Petals that ring when a spirit is near.", "icon": "🔔"},
        ],
        "rewards": [
            {"name": "Druidic charm", "description": "A charm that steadies healing magic.",
             "category": "Artifact", "icon": "🪬"},
            {"name": "Keeper's map", "description": "A living map of hidden forest paths.",
             "category": "Knowledge", "icon": "📜"},
        ],
        "completion_criteria": "The quest is complete when the cleansed heartstone rings the spirit bells and the grove's paths become safe again.",
        "image_search_query": "fantasy enchanted forest RPG environment glowing ancient trees concept art",
    }

def test_image_query_prompt_targets_fantasy_game_art():
    assert "Google Images" in IMAGE_QUERY_PROMPT
    assert "fantasy" in IMAGE_QUERY_PROMPT
    assert "concept art" in IMAGE_QUERY_PROMPT
    assert "video game environment" in IMAGE_QUERY_PROMPT
    assert 'must contain "fantasy"' in IMAGE_QUERY_PROMPT


def test_generate_quest_returns_structured_items_and_distinct_character_icons(monkeypatch):
    client = Mock(models=Mock(generate_content=Mock(
        return_value=SimpleNamespace(text=json.dumps(valid_payload())))))
    monkeypatch.setattr(generator.settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(generator.genai, "Client", Mock(return_value=client))
    monkeypatch.setattr(generator, "get_last_quests", lambda: [])

    quest = generator.generate_quest("Enchanted Forest", 3)

    assert len(quest.tasks) == 3
    assert all(task.title and task.description and task.action and task.icon for task in quest.tasks)
    assert len(quest.characters) == 2
    assert quest.characters[0].icon != quest.characters[1].icon
    assert all(element.name and element.description and element.icon for element in quest.magical_elements)
    assert all(challenge.name and challenge.description and challenge.threat and challenge.icon
               for challenge in quest.challenges)
    assert all(reward.name and reward.description and reward.icon for reward in quest.rewards)


def test_forest_alias_tier_three_contains_required_phrases_and_unique_title(monkeypatch):
    prior_quest = Quest.model_validate({**valid_payload(), "title": "The Whispering Grove"})
    client = Mock(models=Mock(generate_content=Mock(
        return_value=SimpleNamespace(text=json.dumps(valid_payload())))))
    monkeypatch.setattr(generator.settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(generator.genai, "Client", Mock(return_value=client))
    monkeypatch.setattr(generator, "get_last_quests", lambda: [prior_quest])

    quest = generator.generate_quest("forest", 3)

    description = f"{quest.main_objective} {quest.story}".casefold()
    assert quest.realm == "Enchanted Forest"
    assert quest.title != prior_quest.title
    assert "seal the ancient curse" in description
    assert "tier 3 challenges" in description


def test_missing_or_duplicate_icons_get_safe_distinct_fallbacks():
    payload = valid_payload()
    payload["characters"][0].pop("icon")
    payload["characters"][1]["icon"] = "🧙"
    payload["tasks"][0].pop("icon")
    payload["magical_elements"][0].pop("icon")
    payload["challenges"][0].pop("icon")
    payload["rewards"][0].pop("icon")

    quest = Quest.model_validate(payload)

    assert quest.tasks[0].icon == "🗺️"
    assert quest.magical_elements[0].icon == "✨"
    assert quest.challenges[0].icon == "⚠️"
    assert quest.rewards[0].icon == "🏆"
    assert quest.characters[0].icon != quest.characters[1].icon


def test_variable_list_lengths_validate_at_supported_bounds():
    payload = valid_payload()
    payload["tasks"] *= 2
    payload["characters"] *= 2
    payload["challenges"] = (payload["challenges"] * 3)[:5]
    payload["magical_elements"] = (payload["magical_elements"] * 3)[:5]
    payload["rewards"] *= 2

    quest = Quest.model_validate(payload)

    assert len(quest.tasks) == 6
    assert len(quest.characters) == 4
    assert len(quest.challenges) == 5
    assert len(quest.magical_elements) == 5
    assert len(quest.rewards) == 4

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


def test_generate_quest_rejects_malformed_structured_items(monkeypatch):
    payload = valid_payload()
    payload["tasks"][0].pop("action")
    client = Mock(models=Mock(generate_content=Mock(
        return_value=SimpleNamespace(text=json.dumps(payload)))))
    monkeypatch.setattr(generator.settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(generator.genai, "Client", Mock(return_value=client))
    monkeypatch.setattr(generator, "get_last_quests", lambda: [])

    with pytest.raises(QuestGenerationError, match="quest format"):
        generator.generate_quest("Enchanted Forest", 2)
