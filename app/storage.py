"""Simple in-memory storage for the five most recent quests."""
from collections import deque

from app.schemas import Quest

_history: deque[Quest] = deque(maxlen=5)


def save_quest(quest: Quest) -> None:
    """Save a quest; the oldest entry is discarded after five quests."""
    _history.append(quest)


def get_last_quests() -> list[Quest]:
    """Return stored quests newest first."""
    return list(reversed(_history))


def clear_history() -> None:
    """Clear history. Primarily useful for tests."""
    _history.clear()
