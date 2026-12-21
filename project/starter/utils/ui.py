"""Command-line user interface helpers."""

import sys
from typing import Dict, Optional, TextIO

Flashcard = Dict[str, str]


def prompt_for_answer(
    card: Flashcard,
    output: Optional[TextIO] = None,
) -> str:
    """Display a flashcard front and collect the user's text answer."""
    output = output or sys.stdout
    print(f"Question: {card['front']}", file=output)
    return input("Your answer: ").strip()


def show_feedback(
    is_correct: bool,
    back: str,
    output: Optional[TextIO] = None,
) -> None:
    """Print immediate answer feedback."""
    output = output or sys.stdout
    if is_correct:
        print("Correct!", file=output)
    else:
        print(f"Incorrect. The answer is: {back}", file=output)


def show_summary(
    total: int,
    accuracy: float,
    missed: list[str],
    output: Optional[TextIO] = None,
) -> None:
    """Display end-of-session statistics."""
    output = output or sys.stdout
    print("\nSession Summary", file=output)
    print(f"Total Questions: {total}", file=output)
    print(f"Accuracy: {accuracy:.1f}%", file=output)

    if missed:
        print("Missed Terms:", file=output)
        for term in missed:
            print(f"- {term}", file=output)
    else:
        print("Missed Terms: None", file=output)
