"""Shape of the JSON highscore file.

Only the types are checked here: game rules live in the domain.
"""

from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, OnErrorOmit, TypeAdapter

from pacman.backend.domain.value_objects.highscore import Highscore


class HighscoreEntrySchema(BaseModel):
    """One entry of the highscore file, as stored on disk."""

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
