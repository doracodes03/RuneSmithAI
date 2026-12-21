"""Streamlit rendering checks with mocked API responses."""
from pathlib import Path
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest

from tests.test_generator import valid_payload


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


def test_frontend_renders_variable_structured_items_and_generated_icons():
    quest = valid_payload()
    quest["realm"] = "Enchanted Forest"
    quest["challenge_tier"] = 3
    quest["tasks"] = quest["tasks"][:3]
    quest["characters"] = quest["characters"][:2]
    quest["magical_elements"] = quest["magical_elements"][:2]
    quest["challenges"] = quest["challenges"][:2]
    quest["rewards"] = quest["rewards"][:2]
    post = Mock(return_value=FakeResponse({"quest": quest, "image": None}))
    get = Mock(return_value=FakeResponse({"quests": [], "count": 0}))

    with patch("requests.post", post), patch("requests.get", get):
        script_path = Path(__file__).resolve().parents[1] / "frontend" / "ui.py"
        app = AppTest.from_file(script_path).run()
        app.button[0].click().run()

    assert not app.exception
    rendered_markdown = "\n".join(element.value for element in app.markdown)
    assert "The Whispering Grove" in rendered_markdown
    assert "🗺️ Tasks" in rendered_markdown
    assert "🧙 Characters" in rendered_markdown
    assert "Elder Rowan" in rendered_markdown
    assert "Talla Quickstep" in rendered_markdown
    assert "🧙 Elder Rowan" in rendered_markdown
    assert "🏹 Talla Quickstep" in rendered_markdown
    assert "Find the root shrine" in rendered_markdown
    assert "Cleanse the heartstone" in rendered_markdown
    assert post.call_count == 1


def test_frontend_displays_all_five_returned_history_quests():
    history = []
    for number in range(5, 0, -1):
        quest = valid_payload()
        quest.update({
            "title": f"History Quest {number}",
            "realm": "Enchanted Forest",
            "challenge_tier": 3,
        })
        history.append(quest)
    with patch("requests.get", Mock(return_value=FakeResponse({"quests": history, "count": 5}))):
        script_path = Path(__file__).resolve().parents[1] / "frontend" / "ui.py"
        app = AppTest.from_file(script_path).run()

    assert not app.exception
    assert any("Quest history · 5 most recent" in item.value for item in app.subheader)
    expander_labels = [item.label for item in app.expander]
    assert len(expander_labels) == 5
    assert expander_labels[0].startswith("History Quest 5")
    assert expander_labels[-1].startswith("History Quest 1")

    expanded_markdown = "\n".join(element.value for element in app.markdown)
    assert "Elder Rowan" in expanded_markdown
    assert "Talla Quickstep" in expanded_markdown
    assert "Find the root shrine" in expanded_markdown
    assert "Cleanse the heartstone" in expanded_markdown
