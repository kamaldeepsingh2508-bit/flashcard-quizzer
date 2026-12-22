"""Flashcard Quizzer CLI application."""

import argparse
import sys
from typing import Sequence

from utils.file_handler import FlashcardLoadError, load_flashcards
from utils.quiz_engine import QuizModeFactory, QuizSession
from utils.ui import (
    ColorCodes,
    run_quiz,
    should_use_colors,
    show_error,
    show_summary,
)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the flashcard quizzer CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:])

    Returns:
        Exit code: 0 for success, 1 for file load error
    """
    available_modes = QuizModeFactory.available_modes()
    parser = argparse.ArgumentParser(
        description="Quiz yourself with flashcards in different modes"
    )
    parser.add_argument(
        "-f", "--file", required=True, help="Path to JSON file containing flashcards"
    )
    parser.add_argument(
        "-m",
        "--mode",
        default="sequential",
        choices=available_modes,
        type=str.lower,
        help="Quiz mode (default: sequential)",
    )
    parser.add_argument(
        "--stats", action="store_true", help="Show detailed statistics at end of quiz"
    )

    args = parser.parse_args(argv)

    try:
        flashcards = load_flashcards(args.file)
    except FlashcardLoadError as e:
        show_error(str(e))
        return 1

    mode = QuizModeFactory.create(args.mode, flashcards)

    colors = ColorCodes(enabled=should_use_colors())
    session = QuizSession(mode)

    run_quiz(session, colors)
    show_summary(session.stats, args.stats, colors)
    return 0


if __name__ == "__main__":
    sys.exit(main())
