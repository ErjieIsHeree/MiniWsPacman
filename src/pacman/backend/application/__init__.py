"""Application layer: use cases that orchestrate the domain."""

from pacman.backend.application.use_cases import game_start

__all__: list[str] = ["game_start"]
