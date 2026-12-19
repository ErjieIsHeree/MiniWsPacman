"""Exceptions raised by the domain layer."""


class InvalidConfigError(Exception):
    """Raised when a configuration value breaks a game rule."""


class InvalidHighscoreError(Exception):
    """Raised when a highscore entry breaks a game rule."""


class ConfigSaveError(Exception):
    """Raised when the configuration can't be saved."""


class HighscoreSaveError(Exception):
    """Raised when the highscore table can't be saved."""


# TODO ver donde guardar esto
def check_max_min(
        name: str,
        value: int,
        min_value: int,
        max_value: int,
        exception: type[Exception]
        ) -> None:
    """Check that a configuration value reaches its minimum.

    Args:
        name: Name of the value, shown in the error message.
        value: Value to check.
        min_value: Smallest allowed value.

    Raises:
        InvalidConfigError: If ``value`` is under ``min_value``.
    """
    if not min_value <= value <= max_value:
        raise exception(
            f"{name}: {value!r} is out of range. "
            f"Must be between {min_value} and {max_value}, "
            "both included."
        )
