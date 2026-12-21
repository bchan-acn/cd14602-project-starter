"""Command-line entry point for the Flashcard Quizzer."""

import argparse
import sys
from typing import Dict, Optional, Sequence

from utils.data_loader import FlashcardLoadError, load_flashcards
from utils.quiz_engine import QuizEngine
from utils.quiz_modes import QuizModeFactory
from utils.ui import prompt_for_answer, show_feedback, show_summary


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Study flashcards from a JSON deck.",
    )
    parser.add_argument(
        "-f",
        "--file",
        default="data/glossary.json",
        help="path to a JSON flashcard deck (default: data/glossary.json)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=("sequential", "random", "adaptive"),
        default="sequential",
        help="card ordering mode (default: sequential)",
    )
    return parser


def run_quiz(file_path: str, mode_name: str) -> int:
    """Load a deck and run an interactive quiz."""
    try:
        cards = load_flashcards(file_path)
        mode = QuizModeFactory.create(mode_name)
    except (FlashcardLoadError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"\nStarting {mode_name} quiz: {len(cards)} cards")

    def prompt_answer(card: Dict[str, str]) -> str:
        answer = prompt_for_answer(card)
        is_correct = QuizEngine.check_answer(answer, card["back"])
        show_feedback(is_correct, card["back"])
        return answer

    try:
        stats = QuizEngine(cards, mode).run(prompt_answer)
    except (KeyboardInterrupt, EOFError):
        print("\nQuiz interrupted.", file=sys.stderr)
        return 130
    show_summary(stats.total_questions, stats.accuracy, stats.missed_terms)
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Parse CLI arguments and run the application."""
    args = build_parser().parse_args(argv)
    return run_quiz(args.file, args.mode)


if __name__ == "__main__":
    raise SystemExit(main())
