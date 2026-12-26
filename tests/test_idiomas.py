"""Testes da versão em inglês e da troca de idioma do site."""

import io
import re
import subprocess
import sys
from pathlib import Path

import pytest
from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po

from src.models.grafico_espessura_fixa import GraficoEspessuraFixa
from tests.conftest import enviar_csv

RAIZ = Path(__file__).resolve().parent.parent
CATALOGO_EN = RAIZ / "src" / "translations" / "en" / "LC_MESSAGES"


@pytest.fixture
def client_en_com_arquivo(client_en, conteudo_csv_exemplo):
    assert enviar_csv(client_en, conteudo_csv_exemplo).status_code == 302
    return client_en


# --- Escolha do idioma -------------------------------------------------------


def test_site_abre_em_ingles(client_en):
    html = client_en.get("/").get_data(as_text=True)
    assert '<html lang="en">' in html
    assert "VNA Sample Analyzer" in html
    assert "Analisador de Amostras VNA" not in html


def test_parametro_lang_troca_idioma_e_grava_cookie(client_en):
    resposta = client_en.get("/?lang=pt")
    html = resposta.get_data(as_text=True)
    assert '<html lang="pt-BR">' in html
    assert "Analisador de Amostras VNA" in html
    cookie = resposta.headers["Set-Cookie"]
    assert cookie.startswith("idioma=pt")
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie

    # A escolha vale para as próximas páginas, sem o parâmetro
    assert "Sobre o projeto" in client_en.get("/sobre").get_data(as_text=True)


def test_voltar_para_ingles(client_en):
    client_en.get("/?lang=pt")
    html = client_en.get("/sobre?lang=en").get_data(as_text=True)
    assert "About the project" in html
    assert "About the project" in client_en.get("/sobre").get_data(
        as_text=True
    )


@pytest.mark.parametrize("valor", ["fr", "", "PT", "../"])
def test_idioma_desconhecido_usa_ingles(client_en, valor):
    resposta = client_en.get(f"/?lang={valor}")
    assert "VNA Sample Analyzer" in resposta.get_data(as_text=True)
    assert "Set-Cookie" not in resposta.headers


def test_seletor_mantem_os_parametros_da_pagina(client_en_com_arquivo):
    html = client_en_com_arquivo.get(
        "/grafico/rl-espessura-variavel?inicio=1&fim=3&passo=1"
    ).get_data(as_text=True)
    link_pt = re.search(r'href="([^"]+)"[^>]*hreflang="pt-BR"', html).group(1)
    assert link_pt.startswith("/grafico/rl-espessura-variavel?")
    for parametro in ("inicio=1", "fim=3", "passo=1", "lang=pt"):
        assert parametro in link_pt
    assert 'class="idioma-atual" aria-current="true"' in html


# --- Conteúdo em inglês ------------------------------------------------------


def test_informacoes_em_ingles(client_en_com_arquivo):
    html = client_en_com_arquivo.get("/informacoes").get_data(as_text=True)
    assert "Analyzed Sample Information" in html
    assert "X band" in html
    assert "Step 4:" in html


def test_banda_segue_o_idioma_mesmo_depois_do_envio(client_en_com_arquivo):
    html_pt = client_en_com_arquivo.get("/informacoes?lang=pt").get_data(
        as_text=True
    )
    assert "Banda X" in html_pt
    html_en = client_en_com_arquivo.get("/informacoes?lang=en").get_data(
        as_text=True
    )
    assert "X band" in html_en


def test_erros_em_ingles(client_en, conteudo_csv_exemplo):
    conteudo = conteudo_csv_exemplo.replace(b"8.2052", b"x.2052")
    html = enviar_csv(client_en, conteudo).get_data(as_text=True)
    assert "Line 18 of the file does not contain" in html

    html = client_en.get("/nao-existe").get_data(as_text=True)
    assert "Page not found" in html

    html = client_en.post(
        "/enviar-arquivo",
        data={"file": (io.BytesIO(b"abc"), "medida.txt")},
        content_type="multipart/form-data",
    ).get_data(as_text=True)
    assert "Invalid format: upload the .csv file exported by the VNA." in html


def test_validacao_em_ingles(client_en_com_arquivo):
    client_en_com_arquivo.get(
        "/grafico/rl-espessura-variavel?inicio=1&fim=3&passo=0"
    )
    html = client_en_com_arquivo.get("/informacoes").get_data(as_text=True)
    assert "“Step” must be greater than 0." in html


def test_textos_do_javascript_traduzidos(client_en_com_arquivo):
    html = client_en_com_arquivo.get(
        "/grafico/rl-espessura-dinamica?inicio_slider=1&fim_slider=5"
    ).get_data(as_text=True)
    assert 'data-texto-espessura="Thickness: {espessura} mm"' in html
    assert "The minimum thickness must be smaller than the maximum." in html


def test_textos_do_grafico_seguem_o_idioma(app, txt_exemplo):
    grafico = GraficoEspessuraFixa(
        nome_arquivo_csv="amostra.csv",
        caminho_arquivo_txt=txt_exemplo,
        unidade_frequencia="GHz",
        identificador_arquivo="id",
        espessura_amostra=2.3,
    )
    with app.test_request_context("/?lang=en"):
        assert grafico._rotulo_frequencia() == "Frequency (GHz)"
        assert grafico._titulo_arquivo() == "File: amostra.csv"
        png_en = grafico.gerar_png()
    with app.test_request_context("/?lang=pt"):
        assert grafico._rotulo_frequencia() == "Frequência (GHz)"
        png_pt = grafico.gerar_png()
    assert png_en != png_pt


# --- Integridade das traduções ----------------------------------------------


def test_todos_os_textos_tem_traducao(tmp_path):
    """Falha se algum texto marcado no código não tiver tradução em inglês."""
    modelo = tmp_path / "messages.pot"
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
            str(modelo),
            ".",
        ],
        cwd=RAIZ,
        check=True,
        capture_output=True,
    )
    with open(modelo, "rb") as arquivo:
        textos_codigo = {m.id for m in read_po(arquivo) if m.id}
    with open(CATALOGO_EN / "messages.po", "rb") as arquivo:
        catalogo = read_po(arquivo)
    traduzidos = {m.id for m in catalogo if m.id and m.string and not m.fuzzy}
    assert sorted(textos_codigo - traduzidos) == []


def test_mo_compilado_esta_atualizado():
    """O .mo do repositório deve corresponder ao .po (pybabel compile)."""
    with open(CATALOGO_EN / "messages.po", "rb") as arquivo:
        catalogo = read_po(arquivo)
    compilado = io.BytesIO()
    write_mo(compilado, catalogo)
    assert (CATALOGO_EN / "messages.mo").read_bytes() == compilado.getvalue()
