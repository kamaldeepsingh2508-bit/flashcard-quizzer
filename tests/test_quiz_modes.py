"""Tests for quiz engine modes and functionality."""

import random

import pytest

from utils.file_handler import Flashcard
from utils.quiz_engine import (
    AdaptiveMode,
    QuizModeFactory,
    QuizSession,
    RandomMode,
    SequentialMode,
)


class TestSequentialMode:
    """Tests for SequentialMode."""

    def test_sequential_mode_order(self) -> None:
        """Test that SequentialMode presents cards in order."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q3", "A3"),
        ]
        mode = SequentialMode(cards)

        assert mode.next_card() == cards[0]
        assert mode.next_card() == cards[1]
        assert mode.next_card() == cards[2]
        assert mode.next_card() is None

    def test_sequential_mode_single_card(self) -> None:
        """Test SequentialMode with a single card."""
        cards = [Flashcard("Q", "A")]
        mode = SequentialMode(cards)

        assert mode.next_card() == cards[0]
        assert mode.next_card() is None

    def test_sequential_record_result(self) -> None:
        """Test recording results in SequentialMode."""
        cards = [Flashcard("Q1", "A1"), Flashcard("Q2", "A2")]
        mode = SequentialMode(cards)

        mode.next_card()
        mode.record_result(True)
        mode.next_card()
        mode.record_result(False)

    def test_sequential_record_result_no_current_card(self) -> None:
        """Test error when recording result with no current card."""
        mode = SequentialMode([Flashcard("Q", "A")])

        with pytest.raises(RuntimeError, match="No current card"):
            mode.record_result(True)

    def test_sequential_record_result_after_finish(self) -> None:
        """Test error when recording result after quiz finishes."""
        mode = SequentialMode([Flashcard("Q", "A")])

        mode.next_card()
        mode.record_result(True)
        mode.next_card()

        with pytest.raises(RuntimeError, match="No current card"):
            mode.record_result(True)

    def test_sequential_record_result_twice(self) -> None:
        """Test error when recording result twice for same card."""
        mode = SequentialMode([Flashcard("Q1", "A1"), Flashcard("Q2", "A2")])

        mode.next_card()
        mode.record_result(True)

        with pytest.raises(RuntimeError, match="No current card"):
            mode.record_result(False)


class TestRandomMode:
    """Tests for RandomMode."""

    def test_random_mode_covers_all_cards(self) -> None:
        """Test that RandomMode presents all cards."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q3", "A3"),
        ]
        mode = RandomMode(cards)

        presented = []
        while True:
            card = mode.next_card()
            if card is None:
                break
            presented.append(card)

        assert len(presented) == 3
        assert set(presented) == set(cards)

    def test_random_mode_uses_seed(self) -> None:
        """Test that RandomMode respects the random seed."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q3", "A3"),
        ]

        rng1 = random.Random(42)
        mode1 = RandomMode(cards, rng1)
        order1 = []
        while True:
            card = mode1.next_card()
            if card is None:
                break
            order1.append(card)

        rng2 = random.Random(42)
        mode2 = RandomMode(cards, rng2)
        order2 = []
        while True:
            card = mode2.next_card()
            if card is None:
                break
            order2.append(card)

        assert order1 == order2

    def test_random_mode_does_not_modify_input(self) -> None:
        """Test that RandomMode does not modify the input list."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q3", "A3"),
        ]
        original_cards = list(cards)

        mode = RandomMode(cards)
        while mode.next_card() is not None:
            pass

        assert cards == original_cards

    def test_random_mode_single_card(self) -> None:
        """Test RandomMode with a single card."""
        cards = [Flashcard("Q", "A")]
        mode = RandomMode(cards)

        assert mode.next_card() == cards[0]
        assert mode.next_card() is None

    def test_random_mode_record_result_twice(self) -> None:
        """Test error when recording result twice for same card."""
        mode = RandomMode([Flashcard("Q1", "A1"), Flashcard("Q2", "A2")])

        mode.next_card()
        mode.record_result(True)

        with pytest.raises(RuntimeError, match="No current card"):
            mode.record_result(False)


class TestAdaptiveMode:
    """Tests for AdaptiveMode."""

    def test_adaptive_mode_single_card_correct(self) -> None:
        """Test AdaptiveMode with a single card answered correctly."""
        cards = [Flashcard("Q1", "A1")]
        mode = AdaptiveMode(cards)

        card = mode.next_card()
        assert card == cards[0]
        mode.record_result(True)
        assert mode.next_card() is None

    def test_adaptive_mode_single_card_wrong_three_times(self) -> None:
        """Test AdaptiveMode with single card answered wrong three times."""
        cards = [Flashcard("Q1", "A1")]
        mode = AdaptiveMode(cards)

        for i in range(3):
            card = mode.next_card()
            assert card == cards[0]
            mode.record_result(False)

        assert mode.next_card() is None

    def test_adaptive_mode_missed_card_priority(self) -> None:
        """Test that missed cards have priority in AdaptiveMode."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
        ]
        mode = AdaptiveMode(cards)

        # First card wrong, second card unseen
        card1 = mode.next_card()
        assert card1 == cards[0]
        mode.record_result(False)

        # Next should be card 2 (not done yet, card 1 is missed)
        card2 = mode.next_card()
        assert card2 == cards[1]
        mode.record_result(True)

        # Next should be card 1 again (missed, not shown twice in a row)
        card3 = mode.next_card()
        assert card3 == cards[0]
        mode.record_result(True)

        assert mode.next_card() is None

    def test_adaptive_mode_no_repeat_in_row(self) -> None:
        """Test that same card is not shown twice in a row."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q3", "A3"),
        ]
        mode = AdaptiveMode(cards)

        card1 = mode.next_card()
        assert card1 == cards[0]
        mode.record_result(False)  # Missed

        card2 = mode.next_card()
        assert card2 != cards[0]  # Should not repeat
        mode.record_result(False)  # Also missed

        # Next should be a different missed card
        card3 = mode.next_card()
        assert card3 != card2

    def test_adaptive_mode_with_duplicates(self) -> None:
        """Test AdaptiveMode with duplicate cards in deck."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q1", "A1"),  # Duplicate
        ]
        mode = AdaptiveMode(cards)

        # All three should be presented
        presented = []
        for _ in range(3):
            card = mode.next_card()
            assert card is not None
            presented.append(card)
            mode.record_result(True)

        assert len(presented) == 3
        assert mode.next_card() is None

    def test_adaptive_mode_always_wrong(self) -> None:
        """Test AdaptiveMode when all cards answered wrong."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
        ]
        mode = AdaptiveMode(cards)

        # Try each card 3 times
        attempts = 0
        while True:
            card = mode.next_card()
            if card is None:
                break
            mode.record_result(False)
            attempts += 1

        assert attempts == 6  # 2 cards * 3 attempts each

    def test_adaptive_mode_zero_answers(self) -> None:
        """Test AdaptiveMode ending with no answers submitted."""
        cards = [Flashcard("Q1", "A1")]
        mode = AdaptiveMode(cards)

        card = mode.next_card()
        assert card is not None
        # Don't call record_result, just get next card
        # This should still present the same card
        card2 = mode.next_card()
        # Same card should be presented again (not done, unseen)
        assert card2 == card

    def test_adaptive_mode_same_instance_twice(self) -> None:
        """Test AdaptiveMode with same card instance appearing twice in deck."""
        c = Flashcard("Q", "A")
        cards = [c, c]
        mode = AdaptiveMode(cards)

        # First presentation of the card
        card1 = mode.next_card()
        assert card1 is c
        mode.record_result(True)

        # Second presentation of the same instance should be presented
        card2 = mode.next_card()
        assert card2 is c
        mode.record_result(True)

        # Should not be presented again after both are done
        card3 = mode.next_card()
        assert card3 is None

    def test_adaptive_mode_record_result_twice(self) -> None:
        """Test error when recording result twice for same card."""
        mode = AdaptiveMode([Flashcard("Q1", "A1"), Flashcard("Q2", "A2")])

        mode.next_card()
        mode.record_result(True)

        with pytest.raises(RuntimeError, match="No current card"):
            mode.record_result(False)

    def test_adaptive_mode_no_repeat_content(self) -> None:
        """Test not twice in a row compares content, not position."""
        a = Flashcard("Q1", "A1")
        b = Flashcard("Q2", "A2")
        cards = [a, a, b]
        mode = AdaptiveMode(cards)

        # First card wrong (index 0)
        card1 = mode.next_card()
        assert card1 == a
        mode.record_result(False)

        # Next should not be index 0 again (same content)
        card2 = mode.next_card()
        assert card2 != a or card2 == b
        # Should prefer a different card if available
        if len([c for c in cards if c != a]) > 0:
            assert card2 == b

        mode.record_result(True)

        # Next should be card at index 1 (same content as index 0)
        card3 = mode.next_card()
        assert card3 == a


class TestQuizModeFactory:
    """Tests for QuizModeFactory."""

    def test_quiz_mode_factory_sequential(self) -> None:
        """Test factory creates SequentialMode."""
        cards = [Flashcard("Q1", "A1")]
        mode = QuizModeFactory.create("sequential", cards)
        assert isinstance(mode, SequentialMode)

    def test_quiz_mode_factory_random(self) -> None:
        """Test factory creates RandomMode."""
        cards = [Flashcard("Q1", "A1")]
        mode = QuizModeFactory.create("random", cards)
        assert isinstance(mode, RandomMode)

    def test_quiz_mode_factory_adaptive(self) -> None:
        """Test factory creates AdaptiveMode."""
        cards = [Flashcard("Q1", "A1")]
        mode = QuizModeFactory.create("adaptive", cards)
        assert isinstance(mode, AdaptiveMode)

    def test_quiz_mode_factory_case_insensitive(self) -> None:
        """Test factory is case-insensitive."""
        cards = [Flashcard("Q1", "A1")]
        mode1 = QuizModeFactory.create("SEQUENTIAL", cards)
        mode2 = QuizModeFactory.create("Sequential", cards)
        assert isinstance(mode1, SequentialMode)
        assert isinstance(mode2, SequentialMode)

    def test_quiz_mode_factory_invalid_mode(self) -> None:
        """Test factory raises error for invalid mode."""
        cards = [Flashcard("Q1", "A1")]
        with pytest.raises(ValueError, match="Unknown quiz mode"):
            QuizModeFactory.create("invalid", cards)

    def test_quiz_mode_factory_error_lists_valid_modes(self) -> None:
        """Test factory error message lists valid modes."""
        cards = [Flashcard("Q1", "A1")]
        with pytest.raises(ValueError, match="adaptive.*random.*sequential"):
            QuizModeFactory.create("invalid", cards)


class TestQuizSession:
    """Tests for QuizSession."""

    def test_quiz_session_basic_flow(self) -> None:
        """Test basic quiz session flow."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
        ]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        card1 = session.next_card()
        assert card1 == cards[0]
        correct1 = session.submit_answer("A1")
        assert correct1 is True

        card2 = session.next_card()
        assert card2 == cards[1]
        correct2 = session.submit_answer("A2")
        assert correct2 is True

        assert session.next_card() is None

    def test_quiz_session_case_insensitive(self) -> None:
        """Test that quiz session ignores case in answers."""
        cards = [Flashcard("Q", "Answer"), Flashcard("Q2", "Answer2")]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        session.next_card()
        assert session.submit_answer("answer") is True

        session.next_card()
        assert session.submit_answer("ANSWER2") is True

    def test_quiz_session_whitespace_stripped(self) -> None:
        """Test that quiz session strips whitespace from answers."""
        cards = [Flashcard("Q", "Answer"), Flashcard("Q2", "Answer2")]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        session.next_card()
        assert session.submit_answer("  Answer  ") is True

        session.next_card()
        assert session.submit_answer("\tAnswer2\n") is True

    def test_quiz_session_stats_empty(self) -> None:
        """Test stats with no answers submitted."""
        cards = [Flashcard("Q", "A")]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        stats = session.stats
        assert stats.total_questions == 0
        assert stats.correct_answers == 0
        assert stats.accuracy == 0.0
        assert stats.missed_cards == []

    def test_quiz_session_stats_all_correct(self) -> None:
        """Test stats when all answers correct."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
        ]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        session.next_card()
        session.submit_answer("A1")
        session.next_card()
        session.submit_answer("A2")

        stats = session.stats
        assert stats.total_questions == 2
        assert stats.correct_answers == 2
        assert stats.accuracy == 100.0
        assert stats.missed_cards == []

    def test_quiz_session_stats_all_wrong(self) -> None:
        """Test stats when all answers wrong."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
        ]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        session.next_card()
        session.submit_answer("wrong")
        session.next_card()
        session.submit_answer("wrong")

        stats = session.stats
        assert stats.total_questions == 2
        assert stats.correct_answers == 0
        assert stats.accuracy == 0.0
        assert len(stats.missed_cards) == 2

    def test_quiz_session_stats_partial(self) -> None:
        """Test stats with mixed correct and wrong."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q3", "A3"),
        ]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        session.next_card()
        session.submit_answer("A1")  # Correct
        session.next_card()
        session.submit_answer("wrong")  # Wrong
        session.next_card()
        session.submit_answer("A3")  # Correct

        stats = session.stats
        assert stats.total_questions == 3
        assert stats.correct_answers == 2
        assert stats.accuracy == pytest.approx(66.666, abs=0.01)
        assert len(stats.missed_cards) == 1
        assert stats.missed_cards[0] == cards[1]

    def test_quiz_session_missed_cards_no_duplicates(self) -> None:
        """Test that missed cards list has no duplicates."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q1", "A1"),
        ]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        # Miss card 1
        session.next_card()
        session.submit_answer("wrong")
        # Answer card 2 correctly
        session.next_card()
        session.submit_answer("A2")
        # Miss card 1 again (duplicate)
        session.next_card()
        session.submit_answer("wrong")

        stats = session.stats
        # Missed cards should have card 1 only once
        assert len(stats.missed_cards) == 1
        assert stats.missed_cards[0] == cards[0]

    def test_quiz_session_missed_cards_order(self) -> None:
        """Test that missed cards are in order first missed."""
        cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q3", "A3"),
        ]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        session.next_card()
        session.submit_answer("wrong")  # Miss Q1
        session.next_card()
        session.submit_answer("wrong")  # Miss Q2
        session.next_card()
        session.submit_answer("wrong")  # Miss Q3

        stats = session.stats
        assert stats.missed_cards == cards

    def test_quiz_session_no_current_card(self) -> None:
        """Test error when submitting answer with no current card."""
        cards = [Flashcard("Q", "A")]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        with pytest.raises(RuntimeError, match="No current card"):
            session.submit_answer("A")

    def test_quiz_session_double_submit_sequential(self) -> None:
        """Test that submit_answer twice for same card raises RuntimeError."""
        cards = [Flashcard("Q1", "A1"), Flashcard("Q2", "A2")]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        session.next_card()
        session.submit_answer("A1")

        # Second submit for same card should raise RuntimeError
        with pytest.raises(RuntimeError, match="No current card"):
            session.submit_answer("wrong")

        # Stats should still reflect only one answer
        assert session.stats.total_questions == 1
        assert session.stats.correct_answers == 1

    def test_quiz_session_double_submit_random(self) -> None:
        """Test that submit_answer twice for same card raises RuntimeError."""
        cards = [Flashcard("Q1", "A1"), Flashcard("Q2", "A2")]
        mode = RandomMode(cards)
        session = QuizSession(mode)

        session.next_card()
        session.submit_answer("A1")

        with pytest.raises(RuntimeError, match="No current card"):
            session.submit_answer("wrong")

        assert session.stats.total_questions == 1

    def test_quiz_session_double_submit_adaptive(self) -> None:
        """Test that submit_answer twice raises RuntimeError in AdaptiveMode."""
        cards = [Flashcard("Q1", "A1"), Flashcard("Q2", "A2")]
        mode = AdaptiveMode(cards)
        session = QuizSession(mode)

        session.next_card()
        session.submit_answer("A1")

        with pytest.raises(RuntimeError, match="No current card"):
            session.submit_answer("wrong")

        assert session.stats.total_questions == 1

    def test_quiz_session_submit_before_next_card(self) -> None:
        """Test that submit_answer before any next_card raises RuntimeError."""
        cards = [Flashcard("Q", "A")]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        with pytest.raises(RuntimeError, match="No current card"):
            session.submit_answer("A")

    def test_quiz_session_submit_after_quiz_ends(self) -> None:
        """Test that submit_answer after quiz ends raises RuntimeError."""
        cards = [Flashcard("Q", "A")]
        mode = SequentialMode(cards)
        session = QuizSession(mode)

        session.next_card()
        session.submit_answer("A")
        session.next_card()  # Quiz ends, returns None

        with pytest.raises(RuntimeError, match="No current card"):
            session.submit_answer("A")
