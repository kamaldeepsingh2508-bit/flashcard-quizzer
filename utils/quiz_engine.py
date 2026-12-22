"""Quiz engine for flashcard quizzing with multiple modes."""

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from utils.file_handler import Flashcard


@dataclass(frozen=True)
class SessionStats:
    """Frozen stats object for a quiz session."""

    total_questions: int
    correct_answers: int
    accuracy: float
    missed_cards: list[Flashcard]


class QuizMode(ABC):
    """Abstract base class for quiz modes using Strategy pattern."""

    @abstractmethod
    def next_card(self) -> Optional[Flashcard]:
        """Get the next card to quiz, or None if quiz is finished."""

    @abstractmethod
    def record_result(self, correct: bool) -> None:
        """Record the result for the current card.

        Raises:
            RuntimeError: If there is no current card.
        """


class SequentialMode(QuizMode):
    """Quiz mode that goes through cards sequentially in deck order."""

    def __init__(self, cards: list[Flashcard]) -> None:
        """Initialize with a list of flashcards."""
        self.cards = list(cards)
        self.current_index = -1
        self.result_recorded = False

    def next_card(self) -> Optional[Flashcard]:
        """Get the next card in sequence."""
        self.current_index += 1
        self.result_recorded = False
        if self.current_index < len(self.cards):
            return self.cards[self.current_index]
        return None

    def record_result(self, correct: bool) -> None:
        """Record the result for the current card."""
        if self.current_index < 0 or self.current_index >= len(self.cards):
            raise RuntimeError("No current card to record result for")
        if self.result_recorded:
            raise RuntimeError("No current card to record result for")
        self.result_recorded = True


class RandomMode(QuizMode):
    """Quiz mode that goes through cards in random order."""

    def __init__(
        self, cards: list[Flashcard], rng: Optional[random.Random] = None
    ) -> None:
        """Initialize with a list of flashcards and optional random number generator.

        Never modifies the input list.
        """
        self.cards = list(cards)
        self.rng = rng or random.Random()
        self.rng.shuffle(self.cards)
        self.current_index = -1
        self.result_recorded = False

    def next_card(self) -> Optional[Flashcard]:
        """Get the next card in random order."""
        self.current_index += 1
        self.result_recorded = False
        if self.current_index < len(self.cards):
            return self.cards[self.current_index]
        return None

    def record_result(self, correct: bool) -> None:
        """Record the result for the current card."""
        if self.current_index < 0 or self.current_index >= len(self.cards):
            raise RuntimeError("No current card to record result for")
        if self.result_recorded:
            raise RuntimeError("No current card to record result for")
        self.result_recorded = True


class AdaptiveMode(QuizMode):
    """Quiz mode that adapts based on performance."""

    def __init__(self, cards: list[Flashcard]) -> None:
        """Initialize with a list of flashcards."""
        # Track state by position in deck to handle duplicate cards independently
        self.cards = list(cards)
        self.card_state: dict[int, tuple[int, bool]] = {}
        for i in range(len(self.cards)):
            self.card_state[i] = (0, False)

        self.queue: list[int] = list(range(len(self.cards)))
        self.current_index: Optional[int] = None
        self.last_card: Optional[Flashcard] = None
        self.result_recorded = False

    def next_card(self) -> Optional[Flashcard]:
        """Get the next card, prioritizing missed cards."""
        # Remove completed cards from queue
        self.queue = [i for i in self.queue if not self._is_done(i)]

        if not self.queue:
            self.current_index = None
            self.result_recorded = False
            return None

        # Avoid showing same card content twice in a row if other options exist
        candidates = [i for i in self.queue if self.cards[i] != self.last_card]
        if not candidates:  # Only the last card content is left
            candidates = self.queue

        # Prioritize missed cards among the candidates
        missed_candidates = [i for i in candidates if self._is_missed(i)]
        if missed_candidates:
            self.current_index = missed_candidates[0]
        else:
            self.current_index = candidates[0]

        self.last_card = self.cards[self.current_index]
        self.result_recorded = False
        return self.cards[self.current_index]

    def record_result(self, correct: bool) -> None:
        """Record the result for the current card."""
        if self.current_index is None:
            raise RuntimeError("No current card to record result for")
        if self.result_recorded:
            raise RuntimeError("No current card to record result for")

        attempts, _ = self.card_state[self.current_index]
        self.card_state[self.current_index] = (attempts + 1, correct)
        self.result_recorded = True

    def _is_missed(self, index: int) -> bool:
        """Check if a card has been attempted and answered incorrectly."""
        attempts, correct = self.card_state[index]
        return attempts > 0 and not correct

    def _is_done(self, index: int) -> bool:
        """Check if a card is done (correct or 3 attempts)."""
        attempts, correct = self.card_state[index]
        return correct or attempts >= 3


class QuizModeFactory:
    """Factory for creating quiz modes."""

    _modes: dict[str, type[QuizMode]] = {
        "sequential": SequentialMode,
        "random": RandomMode,
        "adaptive": AdaptiveMode,
    }

    @staticmethod
    def create(mode: str, cards: list[Flashcard]) -> QuizMode:
        """Create a quiz mode by name.

        Args:
            mode: Mode name (case-insensitive): 'sequential', 'random', or 'adaptive'
            cards: List of flashcards

        Returns:
            A QuizMode instance

        Raises:
            ValueError: If mode name is not recognized
        """
        mode_lower = mode.lower()
        mode_class = QuizModeFactory._modes.get(mode_lower)

        if mode_class is None:
            valid_modes = QuizModeFactory.available_modes()
            raise ValueError(
                f"Unknown quiz mode '{mode}'. Valid modes: {', '.join(valid_modes)}"
            )

        assert mode_class is not None
        return mode_class(cards)  # type: ignore[call-arg]

    @staticmethod
    def available_modes() -> list[str]:
        """Get list of available quiz modes.

        Returns:
            List of mode names in alphabetical order
        """
        return sorted(QuizModeFactory._modes.keys())


class QuizSession:
    """Manages a quiz session with a quiz mode."""

    def __init__(self, mode: QuizMode) -> None:
        """Initialize a quiz session with a quiz mode."""
        self.mode = mode
        self.current_card: Optional[Flashcard] = None
        self.total_questions = 0
        self.correct_answers = 0
        self.missed_cards_ordered: list[Flashcard] = []
        self.missed_cards_set: set[Flashcard] = set()

    def next_card(self) -> Optional[Flashcard]:
        """Get the next card to quiz."""
        self.current_card = self.mode.next_card()
        return self.current_card

    def submit_answer(self, answer: str) -> bool:
        """Submit an answer to the current card.

        Args:
            answer: The user's answer

        Returns:
            True if the answer is correct, False otherwise

        Raises:
            RuntimeError: If there is no current card to submit answer for
        """
        if self.current_card is None:
            raise RuntimeError("No current card to submit answer for")

        # Normalize answer: strip whitespace and casefold
        normalized_answer = answer.strip().casefold()
        normalized_back = self.current_card.back.strip().casefold()

        correct = normalized_answer == normalized_back

        self.total_questions += 1
        if correct:
            self.correct_answers += 1
        else:
            if self.current_card not in self.missed_cards_set:
                self.missed_cards_ordered.append(self.current_card)
                self.missed_cards_set.add(self.current_card)

        self.mode.record_result(correct)
        self.current_card = None

        return correct

    @property
    def stats(self) -> SessionStats:
        """Get quiz statistics.

        Returns:
            SessionStats with total_questions, correct_answers, accuracy, missed_cards.
        """
        accuracy = 0.0
        if self.total_questions > 0:
            accuracy = (self.correct_answers / self.total_questions) * 100.0

        return SessionStats(
            total_questions=self.total_questions,
            correct_answers=self.correct_answers,
            accuracy=accuracy,
            missed_cards=list(self.missed_cards_ordered),
        )
