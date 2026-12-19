"""Unit tests for the in-memory quest history."""
from app.schemas import Quest
from app.storage import clear_history, get_last_quests, save_quest


def make_quest(number: int) -> Quest:
    return Quest(
        title=f"Quest {number}",
        realm="Enchanted Forest",
        challenge_tier=1,
        difficulty="Beginner",
        story="A short story.",
        main_objective="Find the lost key.",
        tasks=["Find a clue", "Return the key"],
        characters=["The keeper"],
        challenges=["A locked gate"],
        magical_elements=["A glowing key"],
        rewards=["A silver coin"],
        completion_criteria="Return the key to the keeper.",
        image_search_query="enchanted forest fantasy landscape",
    )


def setup_function():
    clear_history()


def test_history_keeps_only_five_and_returns_newest_first():
    for number in range(1, 7):
        save_quest(make_quest(number))

    quests = get_last_quests()
    assert len(quests) == 5
    assert [quest.title for quest in quests] == [
        "Quest 6", "Quest 5", "Quest 4", "Quest 3", "Quest 2"
    ]
