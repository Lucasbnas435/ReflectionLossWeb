"""
Single source of the file paths used by the application.

- ``static/``: only public files of the site (CSS, JS, images and the example
  file). The ``STATIC_FOLDER_PATH`` variable can point to another folder;
  relative paths start from ``src/``.
- Data folder (default ``instance/data`` at the project root): files
  uploaded by the users, outside ``static/`` so they cannot be reached by
  URL. The ``DATA_FOLDER_PATH`` variable can point to another folder;
  relative paths start from the project root.

The graphs and the download files are generated in memory, so only the data
file of each upload stays on disk.
"""

import os
from pathlib import Path

SRC_FOLDER = Path(__file__).resolve().parent.parent
PROJECT_FOLDER = SRC_FOLDER.parent
DEFAULT_STATIC_FOLDER = SRC_FOLDER / "static"
DEFAULT_DATA_FOLDER = PROJECT_FOLDER / "instance" / "data"


def _path_from_variable(variable: str, default: Path, base: Path) -> Path:
    """
    Path set in the environment variable ``variable`` (relative to
    ``base`` when not absolute), or ``default`` when it is not set.
    """
    value = os.getenv(variable)
    if not value:
        return default
    path = Path(value)
    return path if path.is_absolute() else base / path


def static_folder() -> Path:
    """
    The application's "static" folder. A relative path in
    STATIC_FOLDER_PATH is resolved from ``src/`` (as Flask does with
    ``static_folder``), not from the directory where the server started.
    """
    return _path_from_variable(
        "STATIC_FOLDER_PATH", DEFAULT_STATIC_FOLDER, SRC_FOLDER
    )


def data_folder() -> Path:
    """Folder of the files uploaded by the users (outside ``static/``)."""
    return _path_from_variable(
        "DATA_FOLDER_PATH", DEFAULT_DATA_FOLDER, PROJECT_FOLDER
    )


def ensure_folders() -> None:
    """Creates the data folder if it does not exist yet."""
    data_folder().mkdir(parents=True, exist_ok=True)


def example_file_path() -> Path:
    """Real VNA file offered for download on the upload page."""
    return static_folder() / "files" / "examples" / "example.csv"


def uploaded_csv_path(file_id: str) -> Path:
    """Received CSV; it only exists while it is converted to the .txt."""
    return data_folder() / f"{file_id}.csv"


def generated_txt_path(file_id: str) -> Path:
    """Data file (frequency, e', e'', u', u'') used by the graphs."""
    return data_folder() / f"{file_id}.txt"
