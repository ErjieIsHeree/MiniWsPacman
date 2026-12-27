"""Safe reading of small text files."""

from pathlib import Path

MAX_FILE_BYTES = 1024 * 1024


class FileReadError(Exception):
    """Raised when a text file can't be read."""


def read_small_text(file_path: str) -> str:
    """Return the content of a small UTF-8 text file.

    Args:
        file_path: Path of the file to read.

    Returns:
        The text of the file, without a UTF-8 BOM if it had one.

    Raises:
        FileReadError: If the file can't be opened, is not a regular
            file, is bigger than ``MAX_FILE_BYTES`` or is not valid UTF-8.
    """
    path = Path(file_path)
    try:
        if path.exists() and not path.is_file():
            raise FileReadError("not a regular file")
        with path.open("rb") as file:
            raw = file.read(MAX_FILE_BYTES + 1)
        if len(raw) > MAX_FILE_BYTES:
            raise FileReadError("bigger than 1 MiB")
        return raw.decode("utf-8-sig")
    except (OSError, ValueError) as err:
        # ValueError: text that is not UTF-8, or a path with invalid
        # characters
        raise FileReadError(str(err)) from err
