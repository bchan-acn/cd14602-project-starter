"""JSON flashcard deck loading and validation."""

import json
from pathlib import Path
from typing import List, Dict


class FlashcardLoadError(Exception):
    """Raised when a flashcard deck cannot be loaded or validated."""


def load_flashcards(file_path: str) -> List[Dict[str, str]]:
    """Load flashcards from a list or a ``{"cards": [...]}`` JSON deck."""
    path = Path(file_path)

    try:
        with path.open("r", encoding="utf-8") as deck_file:
            deck = json.load(deck_file)
    except FileNotFoundError as exc:
        raise FlashcardLoadError(f"Deck file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise FlashcardLoadError(
            f"Invalid JSON in {path}: line {exc.lineno}, column {exc.colno}"
        ) from exc
    except OSError as exc:
        message = f"Could not read deck file {path}: {exc}"
        raise FlashcardLoadError(message) from exc

    cards = (
        deck
        if isinstance(deck, list)
        else deck.get("cards") if isinstance(deck, dict) else None
    )
    if not isinstance(cards, list):
        raise FlashcardLoadError(
            "Invalid deck format: expected a JSON array or an object "
            "with a 'cards' array"
        )
    if not cards:
        raise FlashcardLoadError("Deck is empty")

    validated: List[Dict[str, str]] = []
    for index, card in enumerate(cards, start=1):
        if not isinstance(card, dict):
            raise FlashcardLoadError(f"Card {index} must be a JSON object")

        front = card.get("front")
        back = card.get("back")
        if not isinstance(front, str) or not front.strip():
            raise FlashcardLoadError(f"Card {index} has no valid 'front' text")
        if not isinstance(back, str) or not back.strip():
            raise FlashcardLoadError(f"Card {index} has no valid 'back' text")

        validated.append({"front": front.strip(), "back": back.strip()})

    return validated
