"""Periodic removal of the files uploaded by the users."""

import logging
import os
import shutil
import time
from pathlib import Path

from src.utils.paths import data_folder

logger = logging.getLogger(__name__)

DEFAULT_MAX_AGE_HOURS = 24.0


def _max_age_seconds() -> float:
    """Configured maximum age (FILE_MAX_AGE_HOURS), in seconds."""
    try:
        hours = float(os.getenv("FILE_MAX_AGE_HOURS", DEFAULT_MAX_AGE_HOURS))
    except ValueError:
        hours = DEFAULT_MAX_AGE_HOURS
    return hours * 3600


def _last_modified(path: Path) -> float:
    """Latest modification of the file or of any item in the folder."""
    if path.is_file():
        return path.stat().st_mtime
    times = [path.stat().st_mtime]
    times += [item.stat().st_mtime for item in path.rglob("*")]
    return max(times)


def remove_old_files(max_age_seconds: float | None = None) -> int:
    """
    Removes from the data folder the files and folders modified longer ago
    than the maximum age (FILE_MAX_AGE_HOURS variable, default 24 h).
    Returns how many items were removed.
    """
    if max_age_seconds is None:
        max_age_seconds = _max_age_seconds()
    limit = time.time() - max_age_seconds
    removed = 0

    folder = data_folder()
    if not folder.is_dir():
        return 0
    for item in folder.iterdir():
        if item.name == ".gitkeep":
            continue
        try:
            if _last_modified(item) >= limit:
                continue
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
            removed += 1
        except OSError as error:
            logger.warning("Could not remove %s: %s", item, error)

    if removed:
        logger.info("Cleanup removed %d old file(s)/folder(s).", removed)
    return removed
