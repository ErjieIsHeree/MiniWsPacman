"""Exceptions raised by the domain layer."""


class InvalidConfigError(Exception):
    """Raised when a configuration value breaks a game rule."""


class InvalidHighscoreError(Exception):
    """Raised when a configuration value breaks a game rule."""
