"""Core quiz execution logic."""

from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Optional

from utils.quiz_modes import AdaptiveMode, QuizMode

Flashcard = Dict[str, str]


@dataclass
class QuizStats:
    """Results from one quiz session."""

    total_questions: int = 0
    correct_answers: int = 0
    missed_terms: List[str] = field(default_factory=list)

    @property
    def accuracy(self) -> float:
        """Return the percentage of answers that were correct (0.0 if none)."""
        if self.total_questions == 0:
            return 0.0
        return (self.correct_answers / self.total_questions) * 100


class QuizEngine:
    """Run a quiz using a configurable mode strategy."""

    def __init__(self, cards: Iterable[Flashcard], mode: QuizMode) -> None:
        self.cards = list(cards)
        self.mode = mode

    @staticmethod
    def check_answer(answer: str, expected: str) -> bool:
        """Compare answers without regard to case or surrounding whitespace."""
        return answer.strip().casefold() == expected.strip().casefold()

    def run(
        self,
        prompt_answer: Callable[[Flashcard], Optional[str]],
    ) -> QuizStats:
        """Run cards through a prompt callback and return session stats."""
        stats = QuizStats()
        cards = self.mode.order(self.cards)

        for card in cards:
            self._ask_card(card, prompt_answer, stats)

        if isinstance(self.mode, AdaptiveMode):
            missed_card_names = set(stats.missed_terms)
            missed_cards = [
                card for card in cards if card["front"] in missed_card_names
            ]
            stats.missed_terms = []

            for card in missed_cards:
                self._ask_card(card, prompt_answer, stats)

        return stats

    def _ask_card(
        self,
        card: Flashcard,
        prompt_answer: Callable[[Flashcard], Optional[str]],
        stats: QuizStats,
    ) -> bool:
        """Ask one card and update quiz statistics."""
        stats.total_questions += 1
        answer: Optional[str] = prompt_answer(card)
        is_correct = answer is not None and self.check_answer(
            answer,
            card["back"],
        )

        if is_correct:
            stats.correct_answers += 1
        else:
            stats.missed_terms.append(card["front"])

        if isinstance(self.mode, AdaptiveMode):
            self.mode.record_answer(card["front"], is_correct)

        return is_correct
