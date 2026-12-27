"""Highscore table value object and its validation rules."""

import re
from dataclasses import dataclass

from pacman.backend.domain.exceptions import (
    InvalidHighscoreError,
    check_max_min,
)


@dataclass(frozen=True)
class Highscore:
    """Table of the best scores of the game.

    Immutable: use ``create_add()`` to get a new table with one more
    score.

    Attributes:
        highscores: Pairs of player name and score, in no particular
            order. Use ``ordered()`` to get them from best to worst.
        MAX_HS_QTY: Most scores the table can have.
        NAME_MAX_LENGHT: Most characters a player name can have.
        MIN_HS_QTY: Fewest scores the table can have.
        NAME_REGEX: Pattern of a valid name. Not used yet.
        NAME_MIN_LENGHT: Fewest characters a player name can have.
        MAX_POINTS: Biggest score allowed.
        MIN_POINTS: Smallest score allowed.
    """

    highscores: tuple[tuple[str, int], ...] = ()

    # 42 rules
    MAX_HS_QTY: int = 10
    NAME_MAX_LENGHT: int = 10
    # 42 rules
    # Own rules TODO Test and define
    MIN_HS_QTY: int = 0
    NAME_REGEX: str = r"^[a-zA-Z ]{0,10}$"
    NAME_MIN_LENGHT: int = 0
    MAX_POINTS: int = 3333360
    MIN_POINTS: int = 0
    # Own rules

    def __post_init__(self) -> None:
        """Validate the highscore table invariants.

        Raises:
            InvalidHighscoreError: If the table has more than 10 entries,
                a name has more than 10 characters or characters other
                than letters, digits and spaces, or a score is out of its
                limits.
        """
        check_max_min(
            "Highscores quantity",
            len(self.highscores),
            self.MIN_HS_QTY,
            self.MAX_HS_QTY,
            InvalidHighscoreError
            )
        for score in self.highscores:
            name, pts = score
            if not re.fullmatch(r"[A-Za-z0-9 ]{0,10}", name):
                raise InvalidHighscoreError(
                    "Invalid name: only letters, digits and spaces allowed"
                )
            check_max_min(
                "Points",
                pts,
                self.MIN_POINTS,
                self.MAX_POINTS,
                InvalidHighscoreError
                )

    def create_add(self, name: str, score: int) -> Highscore:
        """Return a new table with a score added.

        If the table is full, the new score replaces the lowest one,
        but only if it is higher.

        Args:
            name: Name of the player.
            score: Score reached by the player.

        Returns:
            The new highscore table. This one is not changed.

        Raises:
            InvalidHighscoreError: If the name or the score is invalid.
        """
        hs = self.ordered()

        if len(hs) < 10:
            hs.append((name, score))
            return Highscore(tuple(hs))

        last_hs: tuple[str, int] = hs.pop()
        if last_hs[1] < score:
            hs.append((name, score))
        else:
            hs.append(last_hs)
        return Highscore(tuple(hs))

    def ordered(self) -> list[tuple[str, int]]:
        """Return the scores from the highest to the lowest.

        Returns:
            A new list of pairs of player name and score.
        """
        return sorted(self.highscores, key=lambda hs: hs[1], reverse=True)
