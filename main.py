"""Flashcard Quizzer CLI application."""

import argparse
import sys
from typing import Sequence

from utils.file_handler import FlashcardLoadError, load_flashcards
from utils.quiz_engine import QuizModeFactory, QuizSession
from utils.ui import (
    ColorCodes,
    read_answer,
    should_use_colors,
    show_card,
    show_feedback,
    show_summary,
)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the flashcard quizzer CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:])

    Returns:
        Exit code: 0 for success, 1 for file load error
    """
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
        help="Quiz mode: sequential, random, or adaptive (default: sequential)",
    )
    parser.add_argument(
        "--stats", action="store_true", help="Show detailed statistics at end of quiz"
    )

    args = parser.parse_args(argv)

    try:
        flashcards = load_flashcards(args.file)
    except FlashcardLoadError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    try:
        mode = QuizModeFactory.create(args.mode, flashcards)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    colors = ColorCodes(enabled=should_use_colors())
    session = QuizSession(mode)

    try:
        while True:
            card = session.next_card()
            if card is None:
                break

            show_card(card)

            try:
                answer = read_answer()
            except (KeyboardInterrupt, EOFError):
                answer = None

            if answer is None:
                break

            correct = session.submit_answer(answer)
            show_feedback(correct, card, colors)
            print()

    except KeyboardInterrupt:
        pass
    except EOFError:
        pass

    show_summary(session.stats, args.stats, colors)
    return 0


if __name__ == "__main__":
    sys.exit(main())
