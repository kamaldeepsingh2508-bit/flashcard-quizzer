"""User interface for flashcard quizzer."""

import os
import sys
from typing import Optional

from utils.file_handler import Flashcard
from utils.quiz_engine import QuizSession, SessionStats


class ColorCodes:
    """ANSI color codes for terminal output."""

    def __init__(self, enabled: bool = True) -> None:
        """Initialize color codes.

        Args:
            enabled: Whether to use colors (False will use empty strings)
        """
        if enabled:
            self.GREEN = "\033[92m"
            self.RED = "\033[91m"
            self.RESET = "\033[0m"
        else:
            self.GREEN = ""
            self.RED = ""
            self.RESET = ""


def should_use_colors() -> bool:
    """Check if colors should be used.

    Colors are used only if:
    - stdout is a terminal
    - NO_COLOR environment variable is not set

    Returns:
        True if colors should be used
    """
    if not sys.stdout.isatty():
        return False
    if os.environ.get("NO_COLOR"):
        return False
    return True


def show_card(card: Flashcard) -> None:
    """Display the front of a flashcard.

    Args:
        card: The flashcard to display
    """
    print(f"Question: {card.front}")


def read_answer() -> Optional[str]:
    """Read user's answer from stdin.

    Handles "exit" (case-insensitive with whitespace), Ctrl+C, and Ctrl+D.

    Returns:
        The user's answer, or None if exiting or on interrupt
    """
    try:
        answer = input("Your answer: ")
        if answer.strip().lower() == "exit":
            return None
        return answer
    except (KeyboardInterrupt, EOFError):
        return None


def show_feedback(correct: bool, card: Flashcard, colors: ColorCodes) -> None:
    """Show immediate feedback for an answer.

    Args:
        correct: Whether the answer was correct
        card: The flashcard (for showing correct answer)
        colors: ColorCodes instance
    """
    if correct:
        print(f"{colors.GREEN}Correct!{colors.RESET}")
    else:
        print(f"{colors.RED}Incorrect. The answer is: {card.back}{colors.RESET}")


def show_error(message: str) -> None:
    """Display an error message to stderr.

    Args:
        message: The error message to display
    """
    print(f"Error: {message}", file=sys.stderr)


def show_summary(stats: SessionStats, show_stats: bool, colors: ColorCodes) -> None:
    """Show quiz summary with missed cards in table format.

    Args:
        stats: SessionStats from the quiz
        show_stats: Whether to show detailed stats with --stats flag
        colors: ColorCodes instance
    """
    print()
    print("Quiz Summary")
    print("-" * 50)
    print(f"Total Questions: {stats.total_questions}")
    print(f"Accuracy: {stats.accuracy:.1f}%")
    print(f"Missed Terms: {len(stats.missed_cards)}")

    if show_stats:
        incorrect_count = stats.total_questions - stats.correct_answers
        print(f"Correct: {stats.correct_answers}")
        print(f"Incorrect: {incorrect_count}")

    if stats.missed_cards:
        print()
        if show_stats:
            print("Missed Cards:")
            for card in stats.missed_cards:
                print(f"  Q: {card.front}")
                print(f"  A: {card.back}")
        else:
            print("Missed Terms:")
            for card in stats.missed_cards:
                print(f"  - {card.front}")


def run_quiz(session: QuizSession, colors: ColorCodes) -> None:
    """Run the main quiz loop.

    Args:
        session: The quiz session to run
        colors: ColorCodes instance for output formatting
    """
    try:
        while True:
            card = session.next_card()
            if card is None:
                break

            show_card(card)

            answer = read_answer()
            if answer is None:
                break

            correct = session.submit_answer(answer)
            show_feedback(correct, card, colors)
            print()
    except (KeyboardInterrupt, EOFError):
        pass
