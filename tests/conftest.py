import io
import shutil

import pytest

from src.app import create_app
from src.models.vna_data import VnaData
from src.utils.paths import DEFAULT_STATIC_FOLDER

# Real VNA file shipped with the site (also used by the tests)
EXAMPLE_CSV = str(DEFAULT_STATIC_FOLDER / "files" / "examples" / "example.csv")


@pytest.fixture
def example_csv_content() -> bytes:
    with open(EXAMPLE_CSV, "rb") as file:
        return file.read()


@pytest.fixture
def static_folder(monkeypatch, tmp_path):
    """Temporary static and data folders, outside the project."""
    monkeypatch.setenv("STATIC_FOLDER_PATH", str(tmp_path))
    monkeypatch.setenv("DATA_FOLDER_PATH", str(tmp_path / "data"))
    (tmp_path / "files" / "examples").mkdir(parents=True)
    shutil.copy(EXAMPLE_CSV, tmp_path / "files" / "examples" / "example.csv")
    return tmp_path


@pytest.fixture
def app(static_folder):
    return create_app(
        {"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test"}
    )


@pytest.fixture
def client(app):
    """Client without a language preference: the site opens in English."""
    return app.test_client()


@pytest.fixture
def client_pt(app):
    """Client that chose Portuguese (saved in the language cookie)."""
    pt_client = app.test_client()
    pt_client.set_cookie("lang", "pt")
    return pt_client


def upload_csv(client, content: bytes, name: str = "sample.csv"):
    return client.post(
        "/upload",
        data={"file": (io.BytesIO(content), name)},
        content_type="multipart/form-data",
    )


@pytest.fixture
def client_with_file(client, example_csv_content):
    response = upload_csv(client, example_csv_content)
    assert response.status_code == 302
    return client


@pytest.fixture
def example_txt(monkeypatch, tmp_path) -> str:
    """Data .txt file generated from the example CSV."""
    monkeypatch.setenv("DATA_FOLDER_PATH", str(tmp_path))
    shutil.copy(EXAMPLE_CSV, tmp_path / "example.csv")
    vna_data = VnaData("example")
    vna_data.process()
    return vna_data.txt_path
