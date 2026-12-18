"""Highscore table value object and its validation rules."""

import re
from dataclasses import dataclass

from pacman.backend.domain.exceptions import InvalidHighscoreError


@dataclass(frozen=True)
class Highscore:
    """Table of the best scores of the game.

    Attributes:
        highscores: Score of each player, keyed by player name and
            ordered from the highest score to the lowest.
    """

    highscores: list[tuple[str, int]]

    # !! Ignore invalid highscores
    def __post_init__(self) -> None:
        """Validate the highscore table invariants.

        Raises:
            Exception: If the table has more than 10 entries or the
                scores are not ordered from highest to lowest.
        """
        if len(self.highscores) > 10:
            raise InvalidHighscoreError("Can't place more than 10 highscores")
        for score in self.highscores:
            name, pts = score
            if not re.fullmatch(r"[A-Za-z0-9 ]{0,10}", name):
                raise InvalidHighscoreError(
                    "Invalid name. Only common letters, numbers and spaces are allowed"
                )
            if pts < 0:
                raise InvalidHighscoreError("Negative highscore is prohibited")

    def create_add(self, name: str, score: int) -> Highscore:
        hs = self.ordered()
        if not hs:
            hs.append((name, score))
            return Highscore(hs)

        if len(hs) < 10:
            hs.append((name, score))
            return Highscore(hs)

        last_hs: tuple[str, int] = hs.pop()
        if last_hs[1] < score:
            hs.append((name, score))
        else:
            hs.append(last_hs)
        return Highscore(hs)

    def ordered(self) -> list[tuple[str, int]]:
        return sorted(self.highscores, key=lambda hs: hs[1])
