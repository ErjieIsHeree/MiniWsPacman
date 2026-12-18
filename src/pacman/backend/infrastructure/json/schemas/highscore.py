from typing import ClassVar

from pydantic import BaseModel, ConfigDict, OnErrorOmit, TypeAdapter


class HighscoreEntrySchema(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(strict=True)
    name: str
    score: int


highscore_entries_adapter: TypeAdapter[
    list[OnErrorOmit[HighscoreEntrySchema]]
] = TypeAdapter(list[OnErrorOmit[HighscoreEntrySchema]])
