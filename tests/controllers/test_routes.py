import io
import mimetypes
import os
import re
import struct
import zipfile
from pathlib import Path

import pytest

from src.app import create_app
from tests.conftest import upload_csv

# --- Pages and file upload ---------------------------------------------------


def test_static_files_are_served_from_static(client, static_folder):
    (static_folder / "css").mkdir()
    (static_folder / "css" / "styles.css").write_text("body {}")
    assert client.get("/static/css/styles.css").status_code == 200


def test_css_fonts_exist_and_have_a_type():
    """Every font referenced by the stylesheet ships with the site."""
    static = Path(__file__).resolve().parents[2] / "src" / "static"
    css = (static / "css" / "styles.css").read_text(encoding="utf-8")
    fonts = re.findall(r'url\("\.\./(fonts/[^"]+)"\)', css)
    assert len(fonts) == 2
    for font in fonts:
        assert (static / font).is_file()
        assert mimetypes.guess_type(font)[0] == "font/woff2"
    assert (static / "fonts" / "OFL.txt").is_file()


def test_favicon(client, static_folder):
    (static_folder / "images").mkdir(exist_ok=True)
    (static_folder / "images" / "favicon.ico").write_bytes(b"\x00\x00\x01\x00")
    response = client.get("/favicon.ico")
    assert response.status_code == 200
    assert response.mimetype == "image/vnd.microsoft.icon"
    assert 'rel="icon"' in client.get("/").get_data(as_text=True)


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "VNA Sample Analyzer" in response.get_data(as_text=True)


def test_about_page(client):
    response = client.get("/about")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    for author in (
        "Lucas Barbosa Nascimento",
        "Divani Barbosa Gavinier",
        "Maurício Ribeiro Baldan",
    ):
        assert author in html
    assert "10.21708/issn27635325.v7n1.a14204.2025" in html


def test_header_links_to_about(client):
    assert 'href="/about"' in client.get("/").get_data(as_text=True)


def test_footer_asks_for_citation_with_the_doi(client):
    html = client.get("/").get_data(as_text=True)
    assert (
        "If this site was useful for your research, please cite our work "
        "using the DOI: "
    ) in html
    assert (
        'href="https://doi.org/10.21708/issn27635325.v7n1.a14204.2025"' in html
    )


def test_download_example_file(client, example_csv_content):
    response = client.get("/example-file")
    assert response.status_code == 200
    assert response.data == example_csv_content
    assert "example.csv" in response.headers["Content-Disposition"]


def test_information_has_fields_with_labels_and_limits(client_with_file):
    html = client_with_file.get("/information").get_data(as_text=True)
    assert '<label for="variable-start">' in html
    assert 'name="step" step="0.001" min="0.001" max="100" value="1"' in html
    assert (
        'name="slider_max" step="0.001" min="0.001" max="100" value="5"'
        in html
    )


def test_valid_upload_redirects_to_information(client_with_file):
    response = client_with_file.get("/information")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "sample.csv" in html
    assert "2.3 mm" in html
    assert "X band" in html


@pytest.mark.parametrize(
    "content, message",
    [
        (b"a,b\n1,2\n", "lines"),
        (b"\xff\xfe\x00" * 10, "CSV"),
    ],
)
def test_invalid_upload_shows_error(client, static_folder, content, message):
    response = upload_csv(client, content)
    assert response.status_code == 400
    assert message in response.get_data(as_text=True)
    # The invalid file is not kept
    assert not any((static_folder / "data").iterdir())


@pytest.mark.parametrize(
    "data, message",
    [
        ({"file": (io.BytesIO(b"abc"), "measurement.txt")}, "Invalid format"),
        ({}, "Select a .csv file"),
    ],
)
def test_upload_refused_by_the_form_shows_message(client, data, message):
    response = client.post(
        "/upload", data=data, content_type="multipart/form-data"
    )
    assert response.status_code == 200
    assert message in response.get_data(as_text=True)


def test_upload_over_the_size_limit(client):
    content = b"0" * (3 * 1024 * 1024)
    response = upload_csv(client, content)
    assert response.status_code == 413
    html = response.get_data(as_text=True)
    assert "too large" in html
    assert "2 MB" in html


def test_upload_with_invalid_data_line(client, example_csv_content):
    content = example_csv_content.replace(b"8.2052", b"x.2052")
    response = upload_csv(client, content)
    assert response.status_code == 400
    assert "Line 18" in response.get_data(as_text=True)


def test_upload_without_csrf_token_is_refused(
    static_folder, example_csv_content
):
    app = create_app({"SECRET_KEY": "test"})
    response = upload_csv(app.test_client(), example_csv_content)
    assert response.status_code == 302
    assert response.location.endswith("/upload")


# --- Session without a file --------------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        "/information",
        "/graph/mu-epsilon",
        "/graph/rl-fixed-thickness",
        "/graph/rl-variable-thickness?start=1&end=3&step=1",
        "/graph/rl-dynamic-thickness/download?thickness=1",
    ],
)
def test_without_file_redirects_to_upload(client, url):
    response = client.get(url)
    assert response.status_code == 302
    assert response.location.endswith("/upload")


def test_expired_file_redirects_to_upload(client_with_file, static_folder):
    for txt in (static_folder / "data").glob("*.txt"):
        txt.unlink()
    response = client_with_file.get("/information", follow_redirects=True)
    assert "has expired" in response.get_data(as_text=True)


def _cells(line: str) -> list[str]:
    """Cells of a line of a downloaded file (TAB-separated, padded)."""
    return [cell.strip() for cell in line.split("\t")]


# --- Graphs and downloads ---------------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        "/graph/mu-epsilon",
        "/graph/rl-fixed-thickness",
        "/graph/rl-variable-thickness?start=1&end=3&step=0.5",
        "/graph/rl-dynamic-thickness?slider_min=1&slider_max=3",
    ],
)
def test_graphs_are_generated(client_with_file, url):
    response = client_with_file.get(url)
    assert response.status_code == 200
    image = re.search(
        r'src="(/graph/[a-z-]+/image[^"]*)"',
        response.get_data(as_text=True),
    ).group(1)
    image_response = client_with_file.get(image.replace("&amp;", "&"))
    assert image_response.status_code == 200
    assert image_response.mimetype == "image/png"


def test_variable_graph_shows_lowest_rl_thickness(client_with_file):
    response = client_with_file.get(
        "/graph/rl-variable-thickness?start=1&end=5&step=0.5"
    )
    assert "Thickness 3.5 mm" in response.get_data(as_text=True)


def test_download_mu_epsilon(client_with_file):
    response = client_with_file.get("/graph/mu-epsilon/download")
    assert "sample_mu_epsilon.txt" in response.headers["Content-Disposition"]
    lines = response.get_data(as_text=True).splitlines()
    assert _cells(lines[0]) == ["Frequency(GHz)", "e'", "e''", "mu'", "mu''"]
    assert _cells(lines[1]) == [
        "8.2000",
        "3.8805",
        "0.1022",
        "1.0293",
        "0.0095",
    ]
    assert len(lines) == 1602


def test_download_fixed_thickness(client_with_file):
    response = client_with_file.get("/graph/rl-fixed-thickness/download")
    assert "sample_rl_2.3_mm.txt" in response.headers["Content-Disposition"]
    lines = response.get_data(as_text=True).splitlines()
    assert _cells(lines[0]) == ["Frequency(GHz)", "RL(dB)"]
    assert _cells(lines[1])[0] == "8.200000"
    assert _cells(lines[1])[1].startswith("-0.1389")


def test_download_dynamic_thickness(client_with_file):
    response = client_with_file.get(
        "/graph/rl-dynamic-thickness/download?thickness=1.7"
    )
    assert "sample_rl_1.7_mm.txt" in response.headers["Content-Disposition"]
    assert len(response.get_data(as_text=True).splitlines()) == 1602


def test_zip_contains_only_the_requested_range(client_with_file):
    # Downloads of other graphs must not end up in the ZIP
    client_with_file.get("/graph/rl-fixed-thickness/download")
    client_with_file.get("/graph/mu-epsilon/download")
    client_with_file.get(
        "/graph/rl-variable-thickness/download?start=1&end=6&step=1"
    )

    response = client_with_file.get(
        "/graph/rl-variable-thickness/download?start=1&end=3&step=1"
    )
    assert "sample_rl_1-3_mm.zip" in response.headers["Content-Disposition"]
    zip_file = zipfile.ZipFile(io.BytesIO(response.data))
    assert sorted(zip_file.namelist()) == [
        "1.0_mm.txt",
        "2.0_mm.txt",
        "3.0_mm.txt",
        "all_curves.txt",
    ]
    all_curves = zip_file.read("all_curves.txt").decode("utf-8").splitlines()
    assert _cells(all_curves[0]) == [
        "Frequency(GHz)",
        "1.0mm",
        "2.0mm",
        "3.0mm",
    ]
    assert len(_cells(all_curves[1])) == 4


@pytest.mark.parametrize(
    "url, message",
    [
        ("/graph/rl-variable-thickness?start=1&end=3&step=0", "Step"),
        ("/graph/rl-variable-thickness?start=3&end=1&step=1", "smaller"),
        ("/graph/rl-variable-thickness?start=a&end=3&step=1", "number"),
        (
            "/graph/rl-variable-thickness?start=0.1&end=90&step=0.01",
            "maximum",
        ),
        (
            "/graph/rl-dynamic-thickness?slider_min=5&slider_max=2",
            "smaller",
        ),
        ("/graph/rl-dynamic-thickness/download", "Thickness"),
    ],
)
def test_invalid_parameters_go_back_to_information(
    client_with_file, url, message
):
    response = client_with_file.get(url)
    assert response.status_code == 302
    assert response.location.endswith("/information")
    page = client_with_file.get("/information").get_data(as_text=True)
    assert message in page


# --- HTTP errors ------------------------------------------------------------


def test_missing_page_returns_404(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert "Page not found" in response.get_data(as_text=True)


def test_method_not_allowed_returns_405(client_with_file):
    assert client_with_file.post("/graph/mu-epsilon").status_code == 405


# --- Dynamic graph without reloading the page -------------------------------


def test_dynamic_image_returns_png_without_cache(client_with_file):
    response = client_with_file.get(
        "/graph/rl-dynamic-thickness/image"
        "?slider_min=1&slider_max=4&thickness=2.5"
    )
    assert response.status_code == 200
    assert response.mimetype == "image/png"
    assert response.data.startswith(b"\x89PNG")
    assert response.headers["Cache-Control"] == "no-store"


def test_dynamic_image_changes_with_the_thickness(client_with_file):
    url = "/graph/rl-dynamic-thickness/image?slider_min=1&slider_max=4"
    image_1 = client_with_file.get(url + "&thickness=1.5").data
    image_2 = client_with_file.get(url + "&thickness=3.5").data
    assert image_1 != image_2


def test_graphs_and_downloads_do_not_write_files(
    client_with_file, static_folder
):
    for url in (
        "/graph/mu-epsilon/image",
        "/graph/mu-epsilon/download",
        "/graph/rl-fixed-thickness/image",
        "/graph/rl-fixed-thickness/download",
        "/graph/rl-variable-thickness/image?start=1&end=3&step=1",
        "/graph/rl-variable-thickness/download?start=1&end=3&step=1",
        "/graph/rl-dynamic-thickness/image"
        "?slider_min=1&slider_max=4&thickness=2",
        "/graph/rl-dynamic-thickness/download?thickness=2",
    ):
        assert client_with_file.get(url).status_code == 200, url
    # Only the upload's data file stays on disk (the CSV is deleted)
    files = list((static_folder / "data").iterdir())
    assert len(files) == 1
    assert files[0].suffix == ".txt"
    assert not (static_folder / "images").exists()


@pytest.mark.parametrize(
    "query",
    [
        "slider_min=4&slider_max=1&thickness=2",
        "slider_min=1&slider_max=4&thickness=abc",
        "slider_max=4&thickness=2",
    ],
)
def test_dynamic_image_with_invalid_parameters(client_with_file, query):
    response = client_with_file.get(
        "/graph/rl-dynamic-thickness/image?" + query
    )
    assert response.status_code == 400
    assert response.mimetype == "text/plain"


def test_dynamic_image_without_file_redirects(client):
    response = client.get(
        "/graph/rl-dynamic-thickness/image"
        "?slider_min=1&slider_max=4&thickness=2"
    )
    assert response.status_code == 302


def test_dynamic_page_loads_script_and_urls(client_with_file):
    html = client_with_file.get(
        "/graph/rl-dynamic-thickness?slider_min=1&slider_max=4"
    ).get_data(as_text=True)
    assert "js/dynamic_graph.js" in html
    assert 'data-image-url="/graph/rl-dynamic-thickness/image"' in html
    assert 'data-max-thickness="100"' in html
    assert 'onchange="this.form.submit()"' not in html


# --- Security ---------------------------------------------------------------


def test_security_headers(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    assert "Referrer-Policy" in response.headers


def test_session_cookie(client_with_file, app):
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True


def test_secure_cookie_is_configurable(monkeypatch, static_folder):
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "1")
    assert create_app({"SECRET_KEY": "x"}).config["SESSION_COOKIE_SECURE"]


# --- Invalid thickness in the file ------------------------------------------


@pytest.fixture
def client_with_zero_thickness(client, example_csv_content):
    content = example_csv_content.replace(
        b"Sample Thickness:, 2.300000 mm", b"Sample Thickness:, 0.000000 mm"
    )
    assert upload_csv(client, content).status_code == 302
    return client


def test_information_warns_about_invalid_thickness(client_with_zero_thickness):
    html = client_with_zero_thickness.get("/information").get_data(
        as_text=True
    )
    assert "(invalid)" in html
    assert "outside" in html
    # The sample information box opens by itself to show the problem
    assert '<details class="sample-info" open>' in html


def test_sample_information_starts_collapsed(client_with_file):
    html = client_with_file.get("/information").get_data(as_text=True)
    assert '<details class="sample-info">' in html
    assert "Sample information" in html


def test_fixed_graph_refuses_invalid_thickness(client_with_zero_thickness):
    response = client_with_zero_thickness.get("/graph/rl-fixed-thickness")
    assert response.status_code == 302
    assert response.location.endswith("/information")
    image = client_with_zero_thickness.get("/graph/rl-fixed-thickness/image")
    assert image.status_code == 400
    download = client_with_zero_thickness.get(
        "/graph/rl-fixed-thickness/download"
    )
    assert download.status_code == 302


# --- Image resolution (high-density screens) --------------------------------


@pytest.mark.parametrize(
    "scale, size",
    [
        ("1", (1000, 500)),
        ("1.5", (1500, 750)),
        ("2", (1000, 500)),  # a scale that is not offered falls back to 1x
        ("abc", (1000, 500)),
    ],
)
def test_image_at_the_requested_scale(client_with_file, scale, size):
    from PIL import Image

    response = client_with_file.get(
        f"/graph/rl-fixed-thickness/image?scale={scale}"
    )
    assert response.status_code == 200
    assert Image.open(io.BytesIO(response.data)).size == size


def test_pages_offer_srcset(client_with_file):
    html = client_with_file.get(
        "/graph/rl-variable-thickness?start=1&end=3&step=1"
    ).get_data(as_text=True)
    srcset = re.search(r'srcset="([^"]+)"', html).group(1)
    assert srcset.count("scale=") == 2
    assert srcset.endswith(" 1.5x")
    assert "start=1.0" in srcset


def test_env_read_from_the_project_root(monkeypatch, tmp_path, static_folder):
    """The root .env is read even from another working directory."""
    import src.app as app_module

    (tmp_path / "project").mkdir()
    (tmp_path / "project" / ".env").write_text("TEST_ENV_VARIABLE=read\n")
    (tmp_path / "other").mkdir()
    monkeypatch.chdir(tmp_path / "other")
    monkeypatch.delenv("TEST_ENV_VARIABLE", raising=False)
    monkeypatch.setattr(app_module, "PROJECT_FOLDER", tmp_path / "project")
    app_module.create_app({"SECRET_KEY": "x"})
    assert os.environ["TEST_ENV_VARIABLE"] == "read"
    monkeypatch.delenv("TEST_ENV_VARIABLE")


def test_about_links_to_the_authors_lattes(client):
    html = client.get("/about").get_data(as_text=True)
    for cv in ("3562823929568040", "8503400830635447", "7595333636841849"):
        assert f"https://busca-cv-lattes.cnpq.br/curriculo/{cv}" in html
    # External links open in a new tab without access to this page
    assert html.count('target="_blank" rel="noopener noreferrer"') >= 3
    assert html.count("Lattes CV") == 3


# --- Image export ------------------------------------------------------------


@pytest.mark.parametrize(
    ("page", "image", "file_name"),
    [
        (
            "/graph/mu-epsilon",
            "/graph/mu-epsilon/image?download=1",
            "sample_mu_epsilon.png",
        ),
        (
            "/graph/rl-fixed-thickness",
            "/graph/rl-fixed-thickness/image?download=1",
            "sample_rl_2.3_mm.png",
        ),
        (
            "/graph/rl-variable-thickness?start=1&end=3&step=1",
            "/graph/rl-variable-thickness/image?start=1&end=3&step=1"
            "&download=1",
            "sample_rl_1-3_mm.png",
        ),
        (
            "/graph/rl-dynamic-thickness?slider_min=1&slider_max=5"
            "&thickness=2.5",
            "/graph/rl-dynamic-thickness/image?slider_min=1&slider_max=5"
            "&thickness=2.5&download=1",
            "sample_rl_2.5_mm.png",
        ),
    ],
)
def test_graph_image_can_be_downloaded(
    client_with_file, page, image, file_name
):
    html = client_with_file.get(page).get_data(as_text=True)
    link = re.search(r'id="image-download-link" href="([^"]+)"', html)
    assert link is not None
    assert link.group(1).startswith(image.split("?")[0])
    assert "download=1" in link.group(1)

    response = client_with_file.get(image)
    assert response.status_code == 200
    assert response.mimetype == "image/png"
    assert response.headers["Content-Disposition"] == (
        f'attachment; filename="{file_name}"'
    )
    # Exported at twice the base resolution (1000 x 500)
    width, height = struct.unpack(">II", response.data[16:24])
    assert (width, height) == (2000, 1000)
