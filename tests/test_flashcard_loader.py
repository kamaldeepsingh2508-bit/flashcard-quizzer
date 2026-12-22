"""Tests for flashcard loading functionality."""

import json
from pathlib import Path

import pytest

from utils.file_handler import Flashcard, FlashcardLoadError, load_flashcards


class TestLoadValidFlashcards:
    """Tests for valid flashcard loading."""

    def test_load_valid_flashcards_array(self, tmp_path: Path) -> None:
        """Test loading flashcards from an array format."""
        flashcards_file = tmp_path / "cards.json"
        data = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": "A2"},
        ]
        flashcards_file.write_text(json.dumps(data))

        result = load_flashcards(flashcards_file)

        assert len(result) == 2
        assert result[0] == Flashcard(front="Q1", back="A1")
        assert result[1] == Flashcard(front="Q2", back="A2")

    def test_load_valid_flashcards_object_format(self, tmp_path: Path) -> None:
        """Test loading flashcards from object with 'cards' key."""
        flashcards_file = tmp_path / "cards.json"
        data = {
            "cards": [
                {"front": "Q1", "back": "A1"},
                {"front": "Q2", "back": "A2"},
            ]
        }
        flashcards_file.write_text(json.dumps(data))

        result = load_flashcards(flashcards_file)

        assert len(result) == 2
        assert result[0] == Flashcard(front="Q1", back="A1")
        assert result[1] == Flashcard(front="Q2", back="A2")

    def test_load_glossary_json(self) -> None:
        """Test loading the sample glossary.json file."""
        result = load_flashcards("data/glossary.json")

        assert len(result) == 10
        assert result[0].front == "API"
        assert result[0].back == "Application Programming Interface"

    def test_load_python_basics_json(self) -> None:
        """Test loading the sample python_basics.json file."""
        result = load_flashcards("data/python_basics.json")

        assert len(result) == 8
        assert result[0].front == "Which keyword defines a function?"
        assert result[0].back == "def"

    def test_whitespace_stripped_from_front_and_back(self, tmp_path: Path) -> None:
        """Test that whitespace is stripped from front and back fields."""
        flashcards_file = tmp_path / "cards.json"
        data = [
            {"front": "  Q1  ", "back": "\tA1\n"},
        ]
        flashcards_file.write_text(json.dumps(data))

        result = load_flashcards(flashcards_file)

        assert result[0].front == "Q1"
        assert result[0].back == "A1"

    def test_flashcard_is_frozen(self, tmp_path: Path) -> None:
        """Test that Flashcard objects are immutable."""
        flashcards_file = tmp_path / "cards.json"
        data = [{"front": "Q1", "back": "A1"}]
        flashcards_file.write_text(json.dumps(data))

        result = load_flashcards(flashcards_file)

        with pytest.raises(AttributeError):
            result[0].front = "Modified"  # type: ignore[misc]


class TestMissingFile:
    """Tests for missing file error."""

    def test_missing_file(self, tmp_path: Path) -> None:
        """Test error when file does not exist."""
        nonexistent = tmp_path / "nonexistent.json"

        with pytest.raises(FlashcardLoadError, match="File not found"):
            load_flashcards(nonexistent)


class TestDirectoryPath:
    """Tests for directory path error."""

    def test_path_is_directory(self, tmp_path: Path) -> None:
        """Test error when path is a directory."""
        with pytest.raises(FlashcardLoadError, match="Path is a directory"):
            load_flashcards(tmp_path)


class TestInvalidJSON:
    """Tests for invalid JSON error."""

    def test_load_invalid_json(self, tmp_path: Path) -> None:
        """Test error on malformed JSON."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text("{invalid json")

        with pytest.raises(FlashcardLoadError, match="Invalid JSON.*line.*column"):
            load_flashcards(flashcards_file)


class TestNonUTF8File:
    """Tests for non-UTF-8 file error."""

    def test_non_utf8_file(self, tmp_path: Path) -> None:
        """Test error on non-UTF-8 encoded file."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_bytes(b"\xff\xfe{")

        with pytest.raises(FlashcardLoadError, match="not valid UTF-8"):
            load_flashcards(flashcards_file)


class TestTopLevelStructure:
    """Tests for wrong top-level structure error."""

    def test_top_level_string(self, tmp_path: Path) -> None:
        """Test error when top-level is a string."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('"not an array or cards object"')

        with pytest.raises(FlashcardLoadError, match="Top-level structure must be"):
            load_flashcards(flashcards_file)

    def test_top_level_number(self, tmp_path: Path) -> None:
        """Test error when top-level is a number."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text("42")

        with pytest.raises(FlashcardLoadError, match="Top-level structure must be"):
            load_flashcards(flashcards_file)

    def test_object_without_cards_key(self, tmp_path: Path) -> None:
        """Test error when object doesn't have 'cards' key."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('{"data": []}')

        with pytest.raises(FlashcardLoadError, match="Top-level structure must be"):
            load_flashcards(flashcards_file)


class TestEmptyDeck:
    """Tests for empty deck error."""

    def test_empty_array_deck(self, tmp_path: Path) -> None:
        """Test error when deck array is empty."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text("[]")

        with pytest.raises(FlashcardLoadError, match="Deck is empty"):
            load_flashcards(flashcards_file)

    def test_empty_cards_array(self, tmp_path: Path) -> None:
        """Test error when cards array is empty."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('{"cards": []}')

        with pytest.raises(FlashcardLoadError, match="Deck is empty"):
            load_flashcards(flashcards_file)


class TestCardNotObject:
    """Tests for card not being an object error."""

    def test_card_is_string(self, tmp_path: Path) -> None:
        """Test error when card is a string."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('["not an object"]')

        with pytest.raises(FlashcardLoadError, match="Card 1 is not an object"):
            load_flashcards(flashcards_file)

    def test_card_is_number(self, tmp_path: Path) -> None:
        """Test error when card is a number."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text("[42]")

        with pytest.raises(FlashcardLoadError, match="Card 1 is not an object"):
            load_flashcards(flashcards_file)

    def test_card_is_array(self, tmp_path: Path) -> None:
        """Test error when card is an array."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('[["not", "object"]]')

        with pytest.raises(FlashcardLoadError, match="Card 1 is not an object"):
            load_flashcards(flashcards_file)

    def test_second_card_error_has_correct_number(self, tmp_path: Path) -> None:
        """Test that card error includes correct 1-based card number."""
        flashcards_file = tmp_path / "cards.json"
        data = [
            {"front": "Q1", "back": "A1"},
            "invalid second card",
        ]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 2 is not an object"):
            load_flashcards(flashcards_file)


class TestMissingRequiredFields:
    """Tests for missing required fields error."""

    def test_missing_front_field(self, tmp_path: Path) -> None:
        """Test error when 'front' field is missing."""
        flashcards_file = tmp_path / "cards.json"
        data = [{"back": "A1"}]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 1 is missing 'front' field"):
            load_flashcards(flashcards_file)

    def test_load_missing_required_field(self, tmp_path: Path) -> None:
        """Test error when required field is missing."""
        flashcards_file = tmp_path / "cards.json"
        data = [{"front": "Q1"}]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 1 is missing 'back' field"):
            load_flashcards(flashcards_file)

    def test_missing_field_includes_card_number(self, tmp_path: Path) -> None:
        """Test that missing field error includes correct card number."""
        flashcards_file = tmp_path / "cards.json"
        data = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2"},
        ]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 2 is missing 'back' field"):
            load_flashcards(flashcards_file)


class TestNonStringFields:
    """Tests for non-string field error."""

    def test_front_is_number(self, tmp_path: Path) -> None:
        """Test error when 'front' is not a string."""
        flashcards_file = tmp_path / "cards.json"
        data = [{"front": 42, "back": "A1"}]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 1 'front' is not a string"):
            load_flashcards(flashcards_file)

    def test_back_is_array(self, tmp_path: Path) -> None:
        """Test error when 'back' is not a string."""
        flashcards_file = tmp_path / "cards.json"
        data = [{"front": "Q1", "back": [1, 2, 3]}]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 1 'back' is not a string"):
            load_flashcards(flashcards_file)

    def test_non_string_field_includes_card_number(self, tmp_path: Path) -> None:
        """Test that non-string error includes correct card number."""
        flashcards_file = tmp_path / "cards.json"
        data = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": {"nested": "object"}},
        ]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 2 'back' is not a string"):
            load_flashcards(flashcards_file)


class TestCardsNotList:
    """Tests for cards field not being a list error."""

    def test_cards_not_list_number(self, tmp_path: Path) -> None:
        """Test error when 'cards' is a number."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('{"cards": 5}')

        with pytest.raises(FlashcardLoadError, match="'cards' must be a list"):
            load_flashcards(flashcards_file)

    def test_cards_not_list_string(self, tmp_path: Path) -> None:
        """Test error when 'cards' is a string."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('{"cards": "not a list"}')

        with pytest.raises(FlashcardLoadError, match="'cards' must be a list"):
            load_flashcards(flashcards_file)

    def test_cards_not_list_null(self, tmp_path: Path) -> None:
        """Test error when 'cards' is null."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('{"cards": null}')

        with pytest.raises(FlashcardLoadError, match="'cards' must be a list"):
            load_flashcards(flashcards_file)

    def test_cards_not_list_object(self, tmp_path: Path) -> None:
        """Test error when 'cards' is an object."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('{"cards": {"invalid": "object"}}')

        with pytest.raises(FlashcardLoadError, match="'cards' must be a list"):
            load_flashcards(flashcards_file)


class TestUnreadableFile:
    """Tests for unreadable file error."""

    def test_unreadable_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test error when file cannot be read due to permissions."""
        flashcards_file = tmp_path / "cards.json"
        flashcards_file.write_text('[{"front": "Q1", "back": "A1"}]')

        def mock_open(*args: object, **kwargs: object) -> None:
            raise PermissionError("Permission denied")

        monkeypatch.setattr("builtins.open", mock_open)

        with pytest.raises(FlashcardLoadError, match="Cannot read file"):
            load_flashcards(flashcards_file)


class TestBlankFields:
    """Tests for blank field error."""

    def test_blank_front_field(self, tmp_path: Path) -> None:
        """Test error when 'front' is blank after stripping."""
        flashcards_file = tmp_path / "cards.json"
        data = [{"front": "   ", "back": "A1"}]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 1 'front' is blank"):
            load_flashcards(flashcards_file)

    def test_blank_back_field(self, tmp_path: Path) -> None:
        """Test error when 'back' is blank after stripping."""
        flashcards_file = tmp_path / "cards.json"
        data = [{"front": "Q1", "back": "\t\n"}]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 1 'back' is blank"):
            load_flashcards(flashcards_file)

    def test_blank_field_includes_card_number(self, tmp_path: Path) -> None:
        """Test that blank field error includes correct card number."""
        flashcards_file = tmp_path / "cards.json"
        data = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": ""},
        ]
        flashcards_file.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError, match="Card 2 'back' is blank"):
            load_flashcards(flashcards_file)
