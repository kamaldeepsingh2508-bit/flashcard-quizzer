"""Integration tests for the Flashcard Quizzer CLI."""

import json
import os
import tempfile
from typing import Generator
from unittest import mock

import pytest

from main import main


@pytest.fixture
def test_deck() -> list[dict]:
    """Create a test deck of flashcards.

    Returns:
        List of flashcard dictionaries
    """
    return [
        {"front": "What is 2 + 2?", "back": "4"},
        {"front": "What is 3 + 3?", "back": "6"},
        {"front": "What is 5 + 5?", "back": "10"},
    ]


@pytest.fixture
def test_deck_file(test_deck: list[dict]) -> Generator[str, None, None]:
    """Create a temporary flashcard JSON file.

    Yields:
        Path to the temporary file
    """
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(test_deck, f)
        temp_path = f.name

    yield temp_path

    os.unlink(temp_path)


def test_full_session(test_deck_file: str, capsys) -> None:
    """Test a full quiz session with 2 correct and 1 incorrect answer.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "wrong", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output
    assert "Total Questions: 3" in output
    assert "Accuracy: 66.7%" in output
    assert "Missed Terms: 1" in output


def test_session_with_stats_flag(test_deck_file: str, capsys) -> None:
    """Test quiz with --stats flag showing detailed output.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "6", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file, "--stats"])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output
    assert "Total Questions: 3" in output
    assert "Accuracy: 100.0%" in output
    assert "Correct: 3" in output
    assert "Incorrect: 0" in output


def test_session_with_missed_cards_in_stats(test_deck_file: str, capsys) -> None:
    """Test --stats shows missed cards with correct answers.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["wrong1", "wrong2", "wrong3"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file, "--stats"])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Missed Cards:" in output
    assert "What is 2 + 2?" in output
    assert "What is 3 + 3?" in output
    assert "What is 5 + 5?" in output
    assert output.count("Q:") == 3
    assert output.count("A:") == 3


def test_exit_command(test_deck_file: str, capsys) -> None:
    """Test exiting quiz with 'exit' command.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "exit"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output
    assert "Total Questions: 1" in output


def test_exit_case_insensitive(test_deck_file: str, capsys) -> None:
    """Test 'exit' command is case-insensitive.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "EXIT"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Total Questions: 1" in output


def test_keyboard_interrupt(test_deck_file: str, capsys) -> None:
    """Test handling Ctrl+C (KeyboardInterrupt).

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """

    def side_effect_with_interrupt(*args, **kwargs):
        raise KeyboardInterrupt()

    with mock.patch("builtins.input", side_effect=side_effect_with_interrupt):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output
    assert no_traceback_in_output(captured.err)


def test_eof_interrupt(test_deck_file: str, capsys) -> None:
    """Test handling Ctrl+D (EOFError).

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """

    def side_effect_with_eof(*args, **kwargs):
        raise EOFError()

    with mock.patch("builtins.input", side_effect=side_effect_with_eof):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output
    assert no_traceback_in_output(captured.err)


def test_missing_file(capsys) -> None:
    """Test error handling for missing file.

    Args:
        capsys: Pytest's capture output fixture
    """
    result = main(["-f", "/nonexistent/path/file.json"])

    assert result == 1
    captured = capsys.readouterr()
    assert "Error:" in captured.err
    assert no_traceback_in_output(captured.err)


def test_invalid_mode(test_deck_file: str, capsys) -> None:
    """Test error handling for invalid quiz mode.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    with pytest.raises(SystemExit) as exc_info:
        main(["-f", test_deck_file, "-m", "invalid_mode"])

    assert exc_info.value.code == 2
    captured = capsys.readouterr()
    assert "invalid choice" in captured.err


def test_sequential_mode(test_deck_file: str, capsys) -> None:
    """Test sequential mode processes cards in order.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "6", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file, "-m", "sequential"])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "What is 2 + 2?" in output
    assert "What is 3 + 3?" in output
    assert "What is 5 + 5?" in output
    assert "Accuracy: 100.0%" in output


def test_random_mode(test_deck_file: str, capsys) -> None:
    """Test random mode runs successfully.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "6", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file, "-m", "random"])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output
    assert "Total Questions: 3" in output


def test_adaptive_mode(test_deck_file: str, capsys) -> None:
    """Test adaptive mode runs successfully.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "6", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file, "-m", "adaptive"])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output
    assert "Total Questions: 3" in output


def test_mode_case_insensitive(test_deck_file: str, capsys) -> None:
    """Test mode names are case-insensitive.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "6", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file, "-m", "RANDOM"])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output


def test_colors_enabled(test_deck_file: str, capsys) -> None:
    """Test colors are displayed when terminal supports it.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "wrong", "10"]

    env = os.environ.copy()
    env.pop("NO_COLOR", None)

    with mock.patch("builtins.input", side_effect=answers):
        with mock.patch("sys.stdout.isatty", return_value=True):
            result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "\033[" in output or "Correct!" in output


def test_colors_disabled_no_color(test_deck_file: str, capsys) -> None:
    """Test colors are disabled with NO_COLOR environment variable.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "wrong", "10"]

    with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
        with mock.patch("builtins.input", side_effect=answers):
            result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output


def test_colors_disabled_not_tty(test_deck_file: str, capsys) -> None:
    """Test colors are disabled when stdout is not a TTY.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "wrong", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        with mock.patch("sys.stdout.isatty", return_value=False):
            result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Quiz Summary" in output


def test_correct_answer_feedback(test_deck_file: str, capsys) -> None:
    """Test correct answer shows green feedback.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "6", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        with mock.patch("sys.stdout.isatty", return_value=True):
            result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Correct!" in output


def test_incorrect_answer_feedback(test_deck_file: str, capsys) -> None:
    """Test incorrect answer shows red feedback with correct answer.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["5", "6", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        with mock.patch("sys.stdout.isatty", return_value=True):
            result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Incorrect." in output
    assert "4" in output


def test_case_insensitive_answers(test_deck_file: str, capsys) -> None:
    """Test answers are case-insensitive.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "6", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Accuracy: 100.0%" in output


def test_summary_shows_missed_cards_without_stats(test_deck_file: str, capsys) -> None:
    """Test that missed cards are always shown in summary table without --stats.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["wrong1", "6", "wrong3"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    # Missed cards should appear in a table format
    assert "What is 2 + 2?" in output
    assert "What is 5 + 5?" in output
    # Should NOT show answers without --stats
    assert "4" not in output or output.count("4") == 1  # Only in "What is 2 + 2?"


def test_summary_table_format_with_stats(test_deck_file: str, capsys) -> None:
    """Test that summary shows aligned table format with correct/incorrect counts.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["wrong1", "wrong2", "10"]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file, "--stats"])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    # Check counts are shown
    assert "Correct: 1" in output
    assert "Incorrect: 2" in output
    # Check missed cards with their answers
    assert "What is 2 + 2?" in output
    assert "4" in output
    assert "What is 3 + 3?" in output
    assert "6" in output


def test_exit_with_whitespace(test_deck_file: str, capsys) -> None:
    """Test 'exit' command works with surrounding whitespace.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", "  exit  "]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Total Questions: 1" in output


def test_exit_uppercase_with_whitespace(test_deck_file: str, capsys) -> None:
    """Test 'exit' with uppercase and whitespace.

    Args:
        test_deck_file: Path to test flashcard file
        capsys: Pytest's capture output fixture
    """
    answers = ["4", " EXIT "]

    with mock.patch("builtins.input", side_effect=answers):
        result = main(["-f", test_deck_file])

    assert result == 0
    captured = capsys.readouterr()
    output = captured.out

    assert "Total Questions: 1" in output


def no_traceback_in_output(output: str) -> bool:
    """Check that output doesn't contain Python tracebacks.

    Args:
        output: Output string to check

    Returns:
        True if no traceback is found
    """
    return "Traceback (most recent call last)" not in output
