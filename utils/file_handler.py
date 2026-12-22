"""File handling and flashcard loading functionality."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Flashcard:
    """Immutable flashcard with front and back content."""

    front: str
    back: str


class FlashcardLoadError(Exception):
    """Raised when flashcard loading fails."""

    pass


def load_flashcards(path: str | Path) -> list[Flashcard]:
    """
    Load flashcards from a JSON file.

    Supports two formats:
    - Array of objects: [{"front": "...", "back": "..."}, ...]
    - Object with cards key: {"cards": [{"front": "...", "back": "..."}, ...]}

    Args:
        path: Path to the JSON file.

    Returns:
        List of Flashcard objects.

    Raises:
        FlashcardLoadError: If file cannot be loaded or parsed.
    """
    path = Path(path)

    # Try to read and parse JSON
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError as e:
        raise FlashcardLoadError(f"File not found: {path}") from e
    except IsADirectoryError as e:
        raise FlashcardLoadError(f"Path is a directory, not a file: {path}") from e
    except UnicodeDecodeError as e:
        raise FlashcardLoadError(f"File is not valid UTF-8: {path}") from e
    except json.JSONDecodeError as e:
        raise FlashcardLoadError(
            f"Invalid JSON in file: {path} (line {e.lineno}, column {e.colno})"
        ) from e
    except OSError as e:
        raise FlashcardLoadError(f"Cannot read file: {path}") from e

    # Parse the data structure
    cards_data: list[Any] = []

    if isinstance(data, list):
        cards_data = data
    elif isinstance(data, dict) and "cards" in data:
        cards_data = data["cards"]
        if not isinstance(cards_data, list):
            raise FlashcardLoadError(f"'cards' must be a list: {path}")
    else:
        raise FlashcardLoadError(
            f"Top-level structure must be an array or object with 'cards' key: {path}"
        )

    # Check if deck is empty
    if not cards_data:
        raise FlashcardLoadError(f"Deck is empty: {path}")

    # Parse individual cards
    flashcards: list[Flashcard] = []
    for card_num, card in enumerate(cards_data, start=1):
        # Card must be an object
        if not isinstance(card, dict):
            raise FlashcardLoadError(f"Card {card_num} is not an object: {path}")

        # Check for required fields
        if "front" not in card:
            raise FlashcardLoadError(
                f"Card {card_num} is missing 'front' field: {path}"
            )
        if "back" not in card:
            raise FlashcardLoadError(f"Card {card_num} is missing 'back' field: {path}")

        # Fields must be strings
        front = card["front"]
        back = card["back"]

        if not isinstance(front, str):
            raise FlashcardLoadError(f"Card {card_num} 'front' is not a string: {path}")
        if not isinstance(back, str):
            raise FlashcardLoadError(f"Card {card_num} 'back' is not a string: {path}")

        # Strip whitespace and check for blank fields
        front = front.strip()
        back = back.strip()

        if not front:
            raise FlashcardLoadError(f"Card {card_num} 'front' is blank: {path}")
        if not back:
            raise FlashcardLoadError(f"Card {card_num} 'back' is blank: {path}")

        flashcards.append(Flashcard(front=front, back=back))

    return flashcards
