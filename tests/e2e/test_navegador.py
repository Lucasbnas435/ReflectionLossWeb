"""
Testes de ponta a ponta no navegador (Playwright).

Opcionais: não rodam no ``pytest`` comum. Para executá-los:

    pip install playwright
    playwright install chromium
    pytest -m e2e

Para usar um navegador já instalado (ex.: Edge), defina
``E2E_CANAL_NAVEGADOR=msedge``.
"""

import os
import threading

import pytest
from werkzeug.serving import make_server

from tests.conftest import CSV_EXEMPLO

sync_api = pytest.importorskip("playwright.sync_api")

pytestmark = pytest.mark.e2e

URL_DINAMICA = "/grafico/rl-espessura-dinamica?inicio_slider=1&fim_slider=5"


@pytest.fixture(scope="module")
def url_base(tmp_path_factory):
    """Sobe a aplicação real (com CSRF) em uma porta livre."""
    from src.app import create_app

    anterior = os.environ.get("PASTA_DADOS")
    os.environ["PASTA_DADOS"] = str(tmp_path_factory.mktemp("dados"))
    app = create_app({"SECRET_KEY": "e2e"})
    servidor = make_server("127.0.0.1", 0, app, threaded=True)
    thread = threading.Thread(target=servidor.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{servidor.server_port}"
    servidor.shutdown()
    if anterior is None:
        os.environ.pop("PASTA_DADOS", None)
    else:
        os.environ["PASTA_DADOS"] = anterior


@pytest.fixture(scope="module")
def navegador():
    with sync_api.sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(
                channel=os.getenv("E2E_CANAL_NAVEGADOR") or None
            )
        except sync_api.Error as erro:
            pytest.skip(f"Navegador indisponível para o Playwright: {erro}")
        yield browser
        browser.close()


@pytest.fixture
def pagina(navegador, url_base):
    """Página com o arquivo de exemplo já enviado e coleta de erros."""
    contexto = navegador.new_context(viewport={"width": 1366, "height": 768})
    page = contexto.new_page()
    page.erros = []
    page.on("pageerror", lambda erro: page.erros.append(str(erro)))
    page.on(
        "console",
        lambda msg: msg.type == "error" and page.erros.append(msg.text),
    )
    page.goto(url_base + "/enviar-arquivo")
    page.set_input_files("input[type=file]", CSV_EXEMPLO)
    page.click("input[type=submit]")
    page.wait_for_url("**/informacoes")
    yield page
    contexto.close()


def test_slider_atualiza_grafico_sem_recarregar(pagina, url_base):
    pagina.goto(url_base + URL_DINAMICA)
    assert pagina.is_hidden("#botao-atualizar")
    pagina.evaluate("window.semRecarregar = true")

    with pagina.expect_response(lambda r: "/imagem" in r.url) as resposta:
        pagina.eval_on_selector(
            "#espessura_amostra",
            """s => { s.value = '3.5';
                s.dispatchEvent(new Event('input', {bubbles: true}));
                s.dispatchEvent(new Event('change', {bubbles: true})); }""",
        )
    assert resposta.value.status == 200
    assert pagina.evaluate("window.semRecarregar === true")
    # O site abre em inglês
    assert pagina.inner_text("#texto-espessura") == "Thickness: 3.5 mm"
    assert "espessura_amostra=3.5" in pagina.get_attribute(
        "#link-download", "href"
    )
    assert "espessura_amostra=3.5" in pagina.url
    assert pagina.erros == []


def test_faixa_invalida_mostra_mensagem(pagina, url_base):
    pagina.goto(url_base + URL_DINAMICA)
    pagina.fill("input[name=inicio_slider]", "6")
    pagina.dispatch_event("input[name=inicio_slider]", "change")
    assert pagina.is_visible("#mensagem-grafico")
    assert "smaller" in pagina.inner_text("#mensagem-grafico")


def test_troca_de_idioma_mantem_a_espessura_escolhida(pagina, url_base):
    pagina.goto(url_base + URL_DINAMICA)
    assert pagina.get_attribute("html", "lang") == "en"
    with pagina.expect_response(lambda r: "/imagem" in r.url):
        pagina.eval_on_selector(
            "#espessura_amostra",
            """s => { s.value = '2.5';
                s.dispatchEvent(new Event('input', {bubbles: true}));
                s.dispatchEvent(new Event('change', {bubbles: true})); }""",
        )
    pagina.click("a.idioma-opcao[data-idioma='pt']")
    pagina.wait_for_load_state("networkidle")
    assert pagina.get_attribute("html", "lang") == "pt-BR"
    assert pagina.inner_text("#texto-espessura") == "Espessura: 2.5 mm"
    # A escolha fica salva: a próxima página também abre em português
    pagina.goto(url_base + "/sobre")
    assert pagina.inner_text("h1") == "Sobre o projeto"
    assert pagina.erros == []


@pytest.mark.parametrize(
    "caminho",
    [
        "/grafico/mu-epsilon",
        "/grafico/rl-espessura-fixa",
        "/grafico/rl-espessura-variavel?inicio=1&fim=5&passo=0.5",
        "/grafico/rl-espessura-dinamica?inicio_slider=1&fim_slider=5",
    ],
)
@pytest.mark.parametrize("largura, altura", [(1366, 768), (390, 844)])
def test_graficos_carregam_e_cabem_na_tela(
    pagina, url_base, caminho, largura, altura
):
    pagina.set_viewport_size({"width": largura, "height": altura})
    pagina.goto(url_base + caminho)
    pagina.wait_for_load_state("networkidle")
    medidas = pagina.evaluate(
        """() => {
            const img = document.getElementById('imagem-grafico');
            const download = document.getElementById('link-download');
            return {
                larguraImagem: img.naturalWidth,
                fimImagem: img.getBoundingClientRect().bottom,
                fimDownload: download.getBoundingClientRect().bottom,
                larguraConteudo: document.documentElement.scrollWidth,
            };
        }"""
    )
    assert medidas["larguraImagem"] > 0
    assert medidas["fimImagem"] <= altura
    assert medidas["fimDownload"] <= altura
    assert medidas["larguraConteudo"] <= largura
    assert pagina.erros == []
