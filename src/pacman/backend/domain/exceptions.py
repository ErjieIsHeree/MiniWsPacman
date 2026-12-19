"""Exceptions raised by the domain layer."""


class InvalidConfigError(Exception):
    """Raised when a configuration value breaks a game rule."""


class InvalidHighscoreError(Exception):
    """Raised when a highscore entry breaks a game rule."""


class ConfigSaveError(Exception):
    """Raised when the configuration can't be saved."""


class HighscoreSaveError(Exception):
    """Raised when the highscore table can't be saved."""
