"""Highscore table value object and its validation rules."""

import re
from dataclasses import dataclass

from pacman.backend.domain.exceptions import InvalidHighscoreError


@dataclass(frozen=True)
class Highscore:
    """Table of the best scores of the game.

    Attributes:
        highscores: Pairs of player name and score, in no particular
            order. Use ``ordered()`` to get them from best to worst.
    """

    highscores: tuple[tuple[str, int], ...]

    # TODO MAKE VALIDATION FOR EVERY SINGLE DATA
    # !! Ignore invalid highscores
    def __post_init__(self) -> None:
        """Validate the highscore table invariants.

        Raises:
            InvalidHighscoreError: If the table has more than 10 entries,
                a name has more than 10 characters or characters other
                than letters, digits and spaces, or a score is negative.
        """
        if len(self.highscores) > 10:
            raise InvalidHighscoreError("Can't place more than 10 highscores")
        for score in self.highscores:
            name, pts = score
            if not re.fullmatch(r"[A-Za-z0-9 ]{0,10}", name):
                raise InvalidHighscoreError(
                    "Invalid name: only letters, digits and spaces allowed"
                )
            if pts < 0:
                raise InvalidHighscoreError("Negative highscore is prohibited")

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
