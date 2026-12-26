from pathlib import Path

from src.utils.paths import DEFAULT_STATIC_FOLDER, SRC_FOLDER, static_folder


def test_default_is_src_static(monkeypatch):
    monkeypatch.delenv("STATIC_FOLDER_PATH", raising=False)
    assert static_folder() == DEFAULT_STATIC_FOLDER


def test_relative_path_starts_from_src(monkeypatch):
    monkeypatch.setenv("STATIC_FOLDER_PATH", "./static")
    assert static_folder().resolve() == DEFAULT_STATIC_FOLDER.resolve()


def test_absolute_path_is_kept(monkeypatch, tmp_path):
    monkeypatch.setenv("STATIC_FOLDER_PATH", str(tmp_path))
    assert static_folder() == Path(tmp_path)
    assert SRC_FOLDER not in static_folder().parents
