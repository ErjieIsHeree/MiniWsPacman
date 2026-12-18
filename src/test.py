# TODO Delete this file before eval

import sys

from pacman.backend.domain.value_objects.highscore import (
    Highscore,
)
from pacman.backend.infrastructure.json.json_highscore_repository import (
    JsonHighscoreRepository,
)

if len(sys.argv) != 2:
    sys.exit("Dos args minimo")
file_path: str = sys.argv[1]

guau = [
    ("Sannaka", 15420),
    ("Erjie", 12850),
    ("Blinky Fan", 11300),
    ("Player 4", 9870),
    ("Ana", 8200),
    ("Pacgum42", 7650),
    ("Marta", 5400),
    ("Leo", 3120),
    ("Inky", 1500),
    ("Test", 0),
]

hg = Highscore([])

try:
    hs_class = JsonHighscoreRepository().create(file_path, hg)
except Exception as err:  # noqa: BLE001
    print(f"[ERROR]: {err}")
