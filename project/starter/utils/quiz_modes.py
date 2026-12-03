"""Quiz ordering strategies."""

import random
from abc import ABC, abstractmethod
from typing import Dict, Iterable, List, Optional

Flashcard = Dict[str, str]


class QuizMode(ABC):
    """Base interface for flashcard quiz modes."""

    @abstractmethod
    def order(self, cards: Iterable[Flashcard]) -> List[Flashcard]:
        """Return cards in the order used by this quiz mode."""


class SequentialMode(QuizMode):
    """Present cards in their original deck order."""

    def order(self, cards: Iterable[Flashcard]) -> List[Flashcard]:
        return list(cards)


class RandomMode(QuizMode):
    """Present cards in a randomly shuffled order."""

    def __init__(self, seed: Optional[int] = None) -> None:
        self._random = random.Random(seed)

    def order(self, cards: Iterable[Flashcard]) -> List[Flashcard]:
        shuffled = list(cards)
        self._random.shuffle(shuffled)
        return shuffled


class AdaptiveMode(QuizMode):
    """Prioritize cards missed in earlier rounds."""

    def __init__(self) -> None:
        self.missed: set[str] = set()

    def record_answer(self, front: str, correct: bool) -> None:
        if correct:
            self.missed.discard(front)
        else:
            self.missed.add(front)

    def order(self, cards: Iterable[Flashcard]) -> List[Flashcard]:
        card_list = list(cards)
        return sorted(
            card_list,
            key=lambda card: card["front"] not in self.missed,
        )


class QuizModeFactory:
    """Create quiz modes from CLI mode names."""

    @staticmethod
    def create(mode: str) -> QuizMode:
        modes = {
            "sequential": SequentialMode,
            "random": RandomMode,
            "adaptive": AdaptiveMode,
        }
        mode_class = modes.get(mode.lower())
        if mode_class is None:
            raise ValueError(f"Unsupported quiz mode: {mode}")
        return mode_class()
