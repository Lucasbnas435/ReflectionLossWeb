"""Tests of the Portuguese version and of the language switch."""

import io
import re
import subprocess
import sys
from pathlib import Path

import pytest
from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po

from src.models.fixed_thickness_graph import FixedThicknessGraph
from tests.conftest import upload_csv

ROOT = Path(__file__).resolve().parent.parent
PT_CATALOG = ROOT / "src" / "translations" / "pt" / "LC_MESSAGES"


@pytest.fixture
def client_pt_with_file(client_pt, example_csv_content):
    assert upload_csv(client_pt, example_csv_content).status_code == 302
    return client_pt


# --- Language choice ---------------------------------------------------------


def test_site_opens_in_english(client):
    html = client.get("/").get_data(as_text=True)
    assert '<html lang="en">' in html
    assert "VNA Sample Analyzer" in html
    assert "Analisador de Amostras VNA" not in html


def test_lang_parameter_switches_language_and_saves_cookie(client):
    response = client.get("/?lang=pt")
    html = response.get_data(as_text=True)
    assert '<html lang="pt-BR">' in html
    assert "Analisador de Amostras VNA" in html
    cookie = response.headers["Set-Cookie"]
    assert cookie.startswith("lang=pt")
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie

    # The choice applies to the next pages, without the parameter
    assert "Sobre o projeto" in client.get("/about").get_data(as_text=True)


def test_back_to_english(client):
    client.get("/?lang=pt")
    html = client.get("/about?lang=en").get_data(as_text=True)
    assert "About the project" in html
    assert "About the project" in client.get("/about").get_data(as_text=True)


@pytest.mark.parametrize("value", ["fr", "", "PT", "../"])
def test_unknown_language_uses_english(client, value):
    response = client.get(f"/?lang={value}")
    assert "VNA Sample Analyzer" in response.get_data(as_text=True)
    assert "Set-Cookie" not in response.headers


@pytest.mark.parametrize(
    ("lang", "texts"),
    [
        ("en", ["Start analysis", "New analysis", "Download an example"]),
        ("pt", ["Iniciar análise", "Nova análise", "Baixar um arquivo"]),
    ],
)
def test_home_page_texts_and_links(client, lang, texts):
    html = client.get(f"/?lang={lang}").get_data(as_text=True)
    for text in texts:
        assert text in html
    assert 'href="/upload"' in html
    assert 'href="/example-file"' in html


@pytest.mark.parametrize(
    ("lang", "texts"),
    [
        ("en", ["Choose file", "No file selected", 'value="Upload file"']),
        ("pt", ["Escolher arquivo", "Nenhum", 'value="Enviar arquivo"']),
    ],
)
def test_upload_buttons_follow_the_site_language(client, lang, texts):
    html = client.get(f"/upload?lang={lang}").get_data(as_text=True)
    for text in texts:
        assert text in html
    assert "js/upload_form.js" in html


@pytest.mark.parametrize("lang", ["en", "pt"])
def test_upload_image_follows_the_site_language(client, lang):
    html = client.get(f"/upload?lang={lang}").get_data(as_text=True)
    image = f"images/measurement-setup-{lang}.png"
    assert image in html
    assert (ROOT / "src" / "static" / image).is_file()


def test_switcher_keeps_the_page_parameters(client_pt_with_file):
    html = client_pt_with_file.get(
        "/graph/rl-variable-thickness?start=1&end=3&step=1"
    ).get_data(as_text=True)
    link_en = re.search(r'href="([^"]+)"[^>]*hreflang="en"', html).group(1)
    assert link_en.startswith("/graph/rl-variable-thickness?")
    for parameter in ("start=1", "end=3", "step=1", "lang=en"):
        assert parameter in link_en
    assert 'class="language-current" aria-current="true"' in html


# --- Content in Portuguese ---------------------------------------------------


def test_information_in_portuguese(client_pt_with_file):
    html = client_pt_with_file.get("/information").get_data(as_text=True)
    assert "Arquivo: sample.csv" in html
    assert "Banda X" in html
    assert "Plotagem de gráficos" in html
    assert "Informações da amostra" in html
    assert "Gerar gráfico" in html


def test_band_follows_the_language_after_the_upload(client_pt_with_file):
    html_en = client_pt_with_file.get("/information?lang=en").get_data(
        as_text=True
    )
    assert "X band" in html_en
    html_pt = client_pt_with_file.get("/information?lang=pt").get_data(
        as_text=True
    )
    assert "Banda X" in html_pt


def test_errors_in_portuguese(client_pt, example_csv_content):
    content = example_csv_content.replace(b"8.2052", b"x.2052")
    html = upload_csv(client_pt, content).get_data(as_text=True)
    assert "Linha 18 do arquivo não contém" in html

    html = client_pt.get("/does-not-exist").get_data(as_text=True)
    assert "Página não encontrada" in html

    html = client_pt.post(
        "/upload",
        data={"file": (io.BytesIO(b"abc"), "medida.txt")},
        content_type="multipart/form-data",
    ).get_data(as_text=True)
    assert "Formato inválido: envie o arquivo .csv exportado pelo VNA." in html


def test_validation_in_portuguese(client_pt_with_file):
    client_pt_with_file.get(
        "/graph/rl-variable-thickness?start=1&end=3&step=0"
    )
    html = client_pt_with_file.get("/information").get_data(as_text=True)
    assert "“Variação” deve ser maior que 0." in html


def test_javascript_texts_translated(client_pt_with_file):
    html = client_pt_with_file.get(
        "/graph/rl-dynamic-thickness?slider_min=1&slider_max=5"
    ).get_data(as_text=True)
    assert 'data-text-thickness="Espessura: {thickness} mm"' in html
    assert "A espessura mínima deve ser menor que a máxima." in html


def test_graph_texts_follow_the_language(app, example_txt):
    graph = FixedThicknessGraph(
        csv_file_name="sample.csv",
        txt_path=example_txt,
        frequency_unit="GHz",
        file_id="id",
        thickness=2.3,
    )
    with app.test_request_context("/?lang=en"):
        assert graph._frequency_label() == "Frequency (GHz)"
        assert graph._file_title() == "File: sample.csv"
        png_en = graph.generate_png()
    with app.test_request_context("/?lang=pt"):
        assert graph._frequency_label() == "Frequência (GHz)"
        assert graph._file_title() == "Arquivo: sample.csv"
        png_pt = graph.generate_png()
    assert png_en != png_pt


# --- Translation integrity ---------------------------------------------------


def test_every_text_has_a_translation(tmp_path):
    """Fails if a text marked in the code has no Portuguese translation."""
    template = tmp_path / "messages.pot"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "babel.messages.frontend",
            "extract",
            "-F",
            "babel.cfg",
            "-k",
            "lazy_gettext",
            "-k",
            "_",
            "--no-location",
            "-o",
            str(template),
            ".",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    with open(template, "rb") as file:
        code_texts = {m.id for m in read_po(file) if m.id}
    with open(PT_CATALOG / "messages.po", "rb") as file:
        catalog = read_po(file)
    translated = {m.id for m in catalog if m.id and m.string and not m.fuzzy}
    assert sorted(code_texts - translated) == []


def test_compiled_mo_is_up_to_date():
    """The repository's .mo must match the .po (pybabel compile)."""
    with open(PT_CATALOG / "messages.po", "rb") as file:
        catalog = read_po(file)
    compiled = io.BytesIO()
    write_mo(compiled, catalog)
    assert (PT_CATALOG / "messages.mo").read_bytes() == compiled.getvalue()
