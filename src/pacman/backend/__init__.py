"""Game logic: domain, application and infrastructure layers."""

from pacman.backend.application.use_cases import game_start

__all__: list[str] = ["game_start"]
