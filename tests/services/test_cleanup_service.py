import os
import time

from src.services.cleanup_service import remove_old_files
from src.utils.paths import ensure_folders


def _age(path, seconds):
    instant = time.time() - seconds
    os.utime(path, (instant, instant))


def test_removes_only_old_files(static_folder):
    ensure_folders()
    data_folder = static_folder / "data"
    old = data_folder / "old.csv"
    recent = data_folder / "recent.csv"
    gitkeep = data_folder / ".gitkeep"
    for file in (old, recent, gitkeep):
        file.write_text("x")
    _age(old, 2 * 3600)
    _age(gitkeep, 2 * 3600)

    old_folder = static_folder / "data" / "old_folder"
    old_folder.mkdir()
    (old_folder / "mm_1.0mm.txt").write_text("x")
    _age(old_folder / "mm_1.0mm.txt", 2 * 3600)
    _age(old_folder, 2 * 3600)

    removed = remove_old_files(max_age_seconds=3600)

    assert removed == 2
    assert not old.exists()
    assert not old_folder.exists()
    assert recent.exists()
    assert gitkeep.exists()


def test_folder_with_a_recent_file_is_kept(static_folder):
    ensure_folders()
    folder = static_folder / "data" / "in_use"
    folder.mkdir()
    (folder / "mm_1.0mm.txt").write_text("x")
    _age(folder, 2 * 3600)

    assert remove_old_files(max_age_seconds=3600) == 0
    assert folder.exists()
