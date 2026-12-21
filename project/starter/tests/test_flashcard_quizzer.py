"""Tests for flashcard loading, quiz modes, and CLI argument handling."""

import json

import pytest

from main import build_parser
from utils.data_loader import FlashcardLoadError, load_flashcards
from utils.quiz_engine import QuizEngine, QuizStats
from utils.quiz_modes import (
    AdaptiveMode,
    QuizModeFactory,
    RandomMode,
    SequentialMode,
)

CARDS = [
    {"front": "A", "back": "Alpha"},
    {"front": "B", "back": "Beta"},
]


def test_load_array_format(tmp_path):
    """Loading a deck stored as a JSON array returns its cards."""
    deck = tmp_path / "deck.json"
    deck.write_text(json.dumps(CARDS), encoding="utf-8")

    assert load_flashcards(str(deck)) == CARDS


def test_load_cards_object_format(tmp_path):
    """Loading a deck stored as an object with a cards list works."""
    deck = tmp_path / "deck.json"
    deck.write_text(json.dumps({"cards": CARDS}), encoding="utf-8")

    assert load_flashcards(str(deck)) == CARDS


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (json.dumps([]), "Deck is empty"),
        (json.dumps([{"front": "A"}]), "no valid 'back' text"),
        (json.dumps({"cards": "invalid"}), "Invalid deck format"),
        ("not json", "Invalid JSON"),
    ],
)
def test_load_rejects_invalid_decks(tmp_path, content, message):
    """Malformed, empty, or invalid decks raise a descriptive error."""
    deck = tmp_path / "deck.json"
    deck.write_text(content, encoding="utf-8")

    with pytest.raises(FlashcardLoadError, match=message):
        load_flashcards(str(deck))


def test_load_missing_file():
    """Loading a nonexistent file raises an error."""
    with pytest.raises(FlashcardLoadError, match="Deck file not found"):
        load_flashcards("missing.json")


def test_sequential_mode_preserves_order():
    """Sequential mode keeps the original card order."""
    assert SequentialMode().order(CARDS) == CARDS


def test_random_mode_is_deterministic_with_seed():
    """Random mode gives the same order for the same seed."""
    cards = [{"front": str(index), "back": str(index)} for index in range(10)]
    first = RandomMode(seed=42).order(cards)
    second = RandomMode(seed=42).order(cards)

    assert first == second
    assert sorted(card["front"] for card in first) == [
        str(index) for index in range(10)
    ]


def test_adaptive_mode_prioritizes_missed_cards():
    """Adaptive mode orders missed cards first."""
    mode = AdaptiveMode()
    mode.record_answer("A", False)

    ordered = mode.order(CARDS)

    assert ordered[0]["front"] == "A"


def test_mode_factory_create_each_mode():
    """The factory creates each supported mode by name."""
    assert isinstance(QuizModeFactory.create("sequential"), SequentialMode)
    assert isinstance(QuizModeFactory.create("random"), RandomMode)
    assert isinstance(QuizModeFactory.create("adaptive"), AdaptiveMode)


def test_mode_factory_rejects_unknown_mode():
    """The factory raises ValueError for an unknown mode."""
    with pytest.raises(ValueError, match="Unsupported quiz mode"):
        QuizModeFactory.create("unknown")


def test_answer_comparison_is_case_insensitive():
    """Answer checking ignores case and surrounding whitespace."""
    assert QuizEngine.check_answer("  ALPHA  ", "alpha")
    assert not QuizEngine.check_answer("beta", "alpha")


def test_quiz_engine_tracks_accuracy_and_missed_terms():
    """The engine records totals, accuracy, and missed terms."""
    engine = QuizEngine(CARDS, SequentialMode())

    answers = iter(["alpha", "wrong"])
    stats = engine.run(lambda card: next(answers))

    assert stats.total_questions == 2
    assert stats.correct_answers == 1
    assert stats.accuracy == 50.0
    assert stats.missed_terms == ["B"]


def test_adaptive_engine_retries_missed_cards():
    """Adaptive mode re-asks cards that were missed."""
    engine = QuizEngine(CARDS, AdaptiveMode())
    answers = iter(["wrong", "wrong", "wrong", "wrong"])

    stats = engine.run(lambda card: next(answers))

    assert stats.total_questions == 4
    assert stats.correct_answers == 0
    assert stats.accuracy == 0.0
    assert stats.missed_terms == ["A", "B"]


def test_adaptive_engine_removes_missed_card_after_retry():
    """A missed card answered correctly on retry is no longer missed."""
    engine = QuizEngine(CARDS, AdaptiveMode())
    answers = iter(["wrong", "beta", "alpha"])

    stats = engine.run(lambda card: next(answers))

    assert stats.total_questions == 3
    assert stats.correct_answers == 2
    assert stats.accuracy == 66.66666666666666
    assert stats.missed_terms == []


def test_quiz_stats_has_zero_accuracy_for_empty_session():
    """Accuracy is zero when no questions were asked."""
    assert QuizStats().accuracy == 0.0


def test_cli_arguments_accept_long_and_short_names():
    """The CLI parser accepts both long and short option names."""
    parser = build_parser()

    long_args = parser.parse_args(["--mode", "random", "--file", "deck.json"])
    short_args = parser.parse_args(["-m", "adaptive", "-f", "deck.json"])

    assert long_args.mode == "random"
    assert long_args.file == "deck.json"
    assert short_args.mode == "adaptive"
    assert short_args.file == "deck.json"
