"""Shape of the JSON highscore file.

The types and limits of each entry are checked here. The limits are
defined in the domain, which also checks the characters of the names and
the size of the table.
"""

from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, OnErrorOmit, TypeAdapter

from pacman.backend.domain.value_objects.highscore import Highscore


class HighscoreEntrySchema(BaseModel):
    """One entry of the highscore file, as stored on disk.

    Attributes:
        model_config: Pydantic settings. Types are not converted.
        name: Name of the player.
        score: Score reached by the player.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)
    name: str = Field(
        max_length=Highscore.NAME_MAX_LENGHT,
        min_length=Highscore.NAME_MIN_LENGHT
        )
    score: int = Field(ge=Highscore.MIN_POINTS, le=Highscore.MAX_POINTS)


# Entries with a wrong shape are skipped instead of failing the whole file.
highscore_entries_adapter: TypeAdapter[
    list[OnErrorOmit[HighscoreEntrySchema]]
] = TypeAdapter(list[OnErrorOmit[HighscoreEntrySchema]])
