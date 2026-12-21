"""Tests for flashcard loading, quiz modes, and CLI argument handling."""

import json

import pytest

from main import build_parser, main, run_quiz
from utils.data_loader import FlashcardLoadError, load_flashcards
from utils.quiz_engine import QuizEngine, QuizStats
from utils.quiz_modes import (
    AdaptiveMode,
    QuizModeFactory,
    RandomMode,
    SequentialMode,
)
from utils.ui import prompt_for_answer, show_feedback, show_summary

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


def write_deck(tmp_path):
    """Write a small valid deck and return its path as a string."""
    deck = tmp_path / "deck.json"
    deck.write_text(json.dumps(CARDS), encoding="utf-8")
    return str(deck)


def test_prompt_for_answer_shows_question_and_strips_input(
    monkeypatch, capsys
):
    """The prompt prints the card front and returns trimmed input."""
    monkeypatch.setattr("builtins.input", lambda prompt: "  alpha  ")

    answer = prompt_for_answer(CARDS[0])

    assert answer == "alpha"
    assert "Question: A" in capsys.readouterr().out


def test_show_feedback_reports_correct_answer(capsys):
    """Correct answers print a short confirmation."""
    show_feedback(True, "Alpha")

    assert capsys.readouterr().out == "Correct!\n"


def test_show_feedback_reports_incorrect_answer(capsys):
    """Incorrect answers reveal the expected answer."""
    show_feedback(False, "Alpha")

    assert capsys.readouterr().out == "Incorrect. The answer is: Alpha\n"


def test_show_summary_lists_missed_terms(capsys):
    """The summary shows totals, accuracy, and each missed term."""
    show_summary(4, 75.0, ["A", "B"])

    out = capsys.readouterr().out
    assert "Total Questions: 4" in out
    assert "Accuracy: 75.0%" in out
    assert "- A" in out
    assert "- B" in out


def test_show_summary_reports_no_missed_terms(capsys):
    """The summary says None when nothing was missed."""
    show_summary(2, 100.0, [])

    assert "Missed Terms: None" in capsys.readouterr().out


def test_run_quiz_gives_feedback_and_summary(tmp_path, monkeypatch, capsys):
    """A full quiz prints correct and incorrect feedback and a summary."""
    answers = iter(["alpha", "wrong"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    status = run_quiz(write_deck(tmp_path), "sequential")

    out = capsys.readouterr().out
    assert status == 0
    assert "Correct!" in out
    assert "Incorrect. The answer is: Beta" in out
    assert "Total Questions: 2" in out
    assert "Accuracy: 50.0%" in out
    assert "- B" in out


def test_run_quiz_reports_missing_file(tmp_path, capsys):
    """A missing deck file returns a nonzero status and an error."""
    status = run_quiz(str(tmp_path / "missing.json"), "sequential")

    captured = capsys.readouterr()
    assert status == 1
    assert captured.err.startswith("Error:")


def test_run_quiz_reports_unsupported_mode(tmp_path, capsys):
    """An unsupported mode returns a nonzero status and an error."""
    status = run_quiz(write_deck(tmp_path), "bogus")

    captured = capsys.readouterr()
    assert status == 1
    assert "Unsupported quiz mode" in captured.err


@pytest.mark.parametrize("error", [KeyboardInterrupt, EOFError])
def test_run_quiz_handles_interruption_cleanly(
    tmp_path, monkeypatch, capsys, error
):
    """Ctrl+C or end of input exits without a traceback or summary."""

    def interrupt(prompt):
        raise error

    monkeypatch.setattr("builtins.input", interrupt)

    status = run_quiz(write_deck(tmp_path), "sequential")

    captured = capsys.readouterr()
    assert status == 130
    assert "interrupted" in captured.err
    assert "Session Summary" not in captured.out


def test_main_runs_quiz_with_parsed_arguments(tmp_path, monkeypatch, capsys):
    """Main parses arguments and runs the quiz end to end."""
    answers = iter(["alpha", "beta"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    status = main(["-f", write_deck(tmp_path), "-m", "sequential"])

    assert status == 0
    assert "Accuracy: 100.0%" in capsys.readouterr().out


def test_main_returns_error_status_for_bad_deck(tmp_path, capsys):
    """Main returns 1 when the deck cannot be loaded."""
    status = main(["-f", str(tmp_path / "nope.json")])

    assert status == 1
    assert "Error:" in capsys.readouterr().err
