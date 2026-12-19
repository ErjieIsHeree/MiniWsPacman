"""Shape of the JSON highscore file.

Only the types are checked here: game rules live in the domain.
"""

from typing import ClassVar

from pydantic import BaseModel, ConfigDict, OnErrorOmit, TypeAdapter


class HighscoreEntrySchema(BaseModel):
    """One entry of the highscore file, as stored on disk."""

    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)
    name: str
    score: int


# Entries with a wrong shape are skipped instead of failing the whole file.
highscore_entries_adapter: TypeAdapter[
    list[OnErrorOmit[HighscoreEntrySchema]]
] = TypeAdapter(list[OnErrorOmit[HighscoreEntrySchema]])
