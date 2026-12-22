"""Safe reading of small text files."""

from pathlib import Path

MAX_FILE_BYTES = 1024 * 1024


def read_small_text(file_path: str) -> str:
    """Return the content of a small UTF-8 text file.

    Args:
        file_path: Path of the file to read.

    Returns:
        The text of the file, without a UTF-8 BOM if it had one.

    Raises:
        OSError: If the file can't be opened, is not a regular file
            or is bigger than ``MAX_FILE_BYTES``.
        UnicodeDecodeError: If the file is not valid UTF-8.
    """
    path = Path(file_path)
    if path.exists() and not path.is_file():
        raise OSError("not a regular file")
    with path.open("rb") as file:
        raw = file.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise OSError("bigger than 1 MiB")
    return raw.decode("utf-8-sig")
