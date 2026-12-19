"""Shared deterministic folder discovery and column sampling for import previews and cards."""

from __future__ import annotations

from pathlib import Path

SUPPORTED_SUFFIXES = {".xy", ".dat", ".txt"}


def _is_supported_file(path: Path) -> bool:
    """Return True when `path` is a regular file with a supported curve extension."""
    return path.is_file() and path.suffix.casefold() in SUPPORTED_SUFFIXES


def folder_data_paths(folder: Path, recursive: bool) -> tuple[Path, ...]:
    """Discover supported XRR curve files in `folder` sorted deterministically."""
    entries = folder.rglob("*") if recursive else folder.glob("*")
    matched = [path for path in entries if _is_supported_file(path)]
    matched.sort(key=lambda path: path.relative_to(folder).as_posix().casefold())
    return tuple(matched)


def _parse_float_token(tokens: list[str], column: int) -> float | None:
    """Convert `tokens[column]` to float when in bounds, returning None otherwise."""
    if len(tokens) <= column:
        return None
    try:
        return float(tokens[column])
    except ValueError:
        return None


def _parse_column_line(raw: str, column: int) -> float | None:
    """Extract one float at `column` from a non-comment whitespace-delimited data line."""
    line = raw.strip()
    if not line or line.startswith(("#", ";", "//")):
        return None
    return _parse_float_token(line.split(), column)


def _safe_read_lines(path: Path) -> list[str]:
    """Read lines from `path` with UTF-8 fallback, returning empty list on I/O errors."""
    try:
        return path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return []


def read_column_floats(path: Path, column: int = 1) -> tuple[float, ...]:
    """Read real numeric values from a text data column for sidebar sparklines without numpy."""
    if column < 0:
        return ()
    values: list[float] = []
    for line in _safe_read_lines(path):
        parsed = _parse_column_line(line, column)
        if parsed is not None:
            values.append(parsed)
    return tuple(values)
