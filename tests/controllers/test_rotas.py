import io
import os
import re
import zipfile

import pytest

from src.app import create_app
from tests.conftest import enviar_csv

# --- Páginas e envio de arquivo ---------------------------------------------


def test_arquivos_estaticos_sao_servidos_em_static(client, pasta_static):
    (pasta_static / "css").mkdir()
    (pasta_static / "css" / "styles.css").write_text("body {}")
    assert client.get("/static/css/styles.css").status_code == 200


def test_favicon(client, pasta_static):
    (pasta_static / "images").mkdir(exist_ok=True)
    (pasta_static / "images" / "favicon.ico").write_bytes(b"\x00\x00\x01\x00")
    resposta = client.get("/favicon.ico")
    assert resposta.status_code == 200
    assert resposta.mimetype == "image/vnd.microsoft.icon"
    assert 'rel="icon"' in client.get("/").get_data(as_text=True)


def test_home(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "Analisador de Amostras VNA" in resposta.get_data(as_text=True)


def test_pagina_sobre(client):
    resposta = client.get("/sobre")
    html = resposta.get_data(as_text=True)
    assert resposta.status_code == 200
    for autor in (
        "Lucas Barbosa Nascimento",
        "Divani Barbosa Gavinier",
        "Maurício Ribeiro Baldan",
    ):
        assert autor in html
    assert "10.21708/issn27635325.v7n1.a14204.2025" in html


def test_cabecalho_tem_link_para_sobre(client):
    assert 'href="/sobre"' in client.get("/").get_data(as_text=True)


def test_rodape_pede_citacao_pelo_doi(client):
    html = client.get("/").get_data(as_text=True)
    assert (
        "Se este site foi útil para sua pesquisa, cite nosso trabalho usando "
        "o DOI: "
    ) in html
    assert (
        'href="https://doi.org/10.21708/issn27635325.v7n1.a14204.2025"' in html
    )


def test_baixar_arquivo_exemplo(client, conteudo_csv_exemplo):
    resposta = client.get("/arquivo/baixar-arquivo-exemplo")
    assert resposta.status_code == 200
    assert resposta.data == conteudo_csv_exemplo


def test_informacoes_tem_campos_com_rotulos_e_limites(client_com_arquivo):
    html = client_com_arquivo.get("/informacoes").get_data(as_text=True)
    assert '<label for="variavel-inicio">' in html
    assert 'name="passo" step="0.001" min="0.001" max="100" value="1"' in html
    assert (
        'name="fim_slider" step="0.001" min="0.001" max="100" value="5"'
        in html
    )


def test_envio_valido_redireciona_para_informacoes(client_com_arquivo):
    resposta = client_com_arquivo.get("/informacoes")
    html = resposta.get_data(as_text=True)
    assert resposta.status_code == 200
    assert "amostra.csv" in html
    assert "2.3 mm" in html
    assert "Banda X" in html


@pytest.mark.parametrize(
    "conteudo, mensagem",
    [
        (b"a,b\n1,2\n", "linhas"),
        (b"\xff\xfe\x00" * 10, "CSV"),
    ],
)
def test_envio_invalido_mostra_erro(client, pasta_static, conteudo, mensagem):
    resposta = enviar_csv(client, conteudo)
    assert resposta.status_code == 400
    assert mensagem in resposta.get_data(as_text=True)
    # O arquivo inválido não fica salvo
    assert not any((pasta_static / "dados").iterdir())


@pytest.mark.parametrize(
    "dados, mensagem",
    [
        ({"file": (io.BytesIO(b"abc"), "medida.txt")}, "Formato inválido"),
        ({}, "Selecione um arquivo .csv"),
    ],
)
def test_envio_recusado_pelo_formulario_mostra_mensagem(
    client, dados, mensagem
):
    resposta = client.post(
        "/enviar-arquivo", data=dados, content_type="multipart/form-data"
    )
    assert resposta.status_code == 200
    assert mensagem in resposta.get_data(as_text=True)


def test_envio_acima_do_limite_de_tamanho(client):
    conteudo = b"0" * (3 * 1024 * 1024)
    resposta = enviar_csv(client, conteudo)
    assert resposta.status_code == 413
    html = resposta.get_data(as_text=True)
    assert "grande demais" in html
    assert "2 MB" in html


def test_envio_com_linha_de_dados_invalida(client, conteudo_csv_exemplo):
    conteudo = conteudo_csv_exemplo.replace(b"8.2052", b"x.2052")
    resposta = enviar_csv(client, conteudo)
    assert resposta.status_code == 400
    assert "Linha 18" in resposta.get_data(as_text=True)


def test_envio_sem_token_csrf_e_recusado(pasta_static, conteudo_csv_exemplo):
    app = create_app({"SECRET_KEY": "teste"})
    resposta = enviar_csv(app.test_client(), conteudo_csv_exemplo)
    assert resposta.status_code == 302
    assert resposta.location.endswith("/enviar-arquivo")


# --- Sessão sem arquivo ------------------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        "/informacoes",
        "/grafico/mu-epsilon",
        "/grafico/rl-espessura-fixa",
        "/grafico/rl-espessura-variavel?inicio=1&fim=3&passo=1",
        "/grafico/rl-espessura-dinamica/baixar-dados?espessura_amostra=1",
    ],
)
def test_sem_arquivo_redireciona_para_envio(client, url):
    resposta = client.get(url)
    assert resposta.status_code == 302
    assert resposta.location.endswith("/enviar-arquivo")


def test_arquivo_expirado_redireciona_para_envio(
    client_com_arquivo, pasta_static
):
    for txt in (pasta_static / "dados").glob("*.txt"):
        txt.unlink()
    resposta = client_com_arquivo.get("/informacoes", follow_redirects=True)
    assert "expiraram" in resposta.get_data(as_text=True)


# --- Gráficos e downloads ----------------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        "/grafico/mu-epsilon",
        "/grafico/rl-espessura-fixa",
        "/grafico/rl-espessura-variavel?inicio=1&fim=3&passo=0.5",
        "/grafico/rl-espessura-dinamica?inicio_slider=1&fim_slider=3",
    ],
)
def test_graficos_sao_gerados(client_com_arquivo, url):
    resposta = client_com_arquivo.get(url)
    assert resposta.status_code == 200
    imagem = re.search(
        r'src="(/grafico/[a-z-]+/imagem[^"]*)"',
        resposta.get_data(as_text=True),
    ).group(1)
    resposta_imagem = client_com_arquivo.get(imagem.replace("&amp;", "&"))
    assert resposta_imagem.status_code == 200
    assert resposta_imagem.mimetype == "image/png"


def test_grafico_variavel_mostra_espessura_de_menor_rl(client_com_arquivo):
    resposta = client_com_arquivo.get(
        "/grafico/rl-espessura-variavel?inicio=1&fim=5&passo=0.5"
    )
    assert "Espessura 3.5 mm" in resposta.get_data(as_text=True)


def test_baixar_mu_epsilon(client_com_arquivo):
    resposta = client_com_arquivo.get("/grafico/mu-epsilon/baixar-dados")
    assert "amostra_mu_epsilon.txt" in resposta.headers["Content-Disposition"]
    linhas = resposta.get_data(as_text=True).splitlines()
    assert linhas[0] == "F(GHz)\te'\te''\tmu'\tmu''"
    assert linhas[1] == "8.2000\t3.8805\t0.1022\t1.0293\t0.0095"
    assert len(linhas) == 1602


def test_baixar_espessura_fixa(client_com_arquivo):
    resposta = client_com_arquivo.get(
        "/grafico/rl-espessura-fixa/baixar-dados"
    )
    assert "amostra_rl_2.3mm.txt" in resposta.headers["Content-Disposition"]
    linhas = resposta.get_data(as_text=True).splitlines()
    assert linhas[0] == "Frequência(GHz)\tRL(dB)"
    assert linhas[1].startswith("8.200000\t-0.1389")


def test_baixar_espessura_dinamica(client_com_arquivo):
    resposta = client_com_arquivo.get(
        "/grafico/rl-espessura-dinamica/baixar-dados?espessura_amostra=1.7"
    )
    assert "amostra_rl_1.7mm.txt" in resposta.headers["Content-Disposition"]
    assert len(resposta.get_data(as_text=True).splitlines()) == 1602


def test_zip_contem_apenas_a_faixa_pedida(client_com_arquivo):
    # Downloads de outros gráficos não podem entrar no ZIP
    client_com_arquivo.get("/grafico/rl-espessura-fixa/baixar-dados")
    client_com_arquivo.get("/grafico/mu-epsilon/baixar-dados")
    client_com_arquivo.get(
        "/grafico/rl-espessura-variavel/baixar-dados?inicio=1&fim=6&passo=1"
    )

    resposta = client_com_arquivo.get(
        "/grafico/rl-espessura-variavel/baixar-dados?inicio=1&fim=3&passo=1"
    )
    assert "amostra_rl_1-3mm.zip" in resposta.headers["Content-Disposition"]
    arquivo_zip = zipfile.ZipFile(io.BytesIO(resposta.data))
    assert sorted(arquivo_zip.namelist()) == [
        "mm_1.0mm.txt",
        "mm_2.0mm.txt",
        "mm_3.0mm.txt",
        "todos.txt",
    ]
    todos = arquivo_zip.read("todos.txt").decode("utf-8").splitlines()
    assert todos[0] == "Freq(GHz)\t1.0mm\t2.0mm\t3.0mm"
    assert len(todos[1].split("\t")) == 4


@pytest.mark.parametrize(
    "url, mensagem",
    [
        ("/grafico/rl-espessura-variavel?inicio=1&fim=3&passo=0", "Variação"),
        ("/grafico/rl-espessura-variavel?inicio=3&fim=1&passo=1", "menor"),
        ("/grafico/rl-espessura-variavel?inicio=a&fim=3&passo=1", "número"),
        (
            "/grafico/rl-espessura-variavel?inicio=0.1&fim=90&passo=0.01",
            "máximo",
        ),
        (
            "/grafico/rl-espessura-dinamica?inicio_slider=5&fim_slider=2",
            "menor",
        ),
        ("/grafico/rl-espessura-dinamica/baixar-dados", "Espessura"),
    ],
)
def test_parametros_invalidos_voltam_para_informacoes(
    client_com_arquivo, url, mensagem
):
    resposta = client_com_arquivo.get(url)
    assert resposta.status_code == 302
    assert resposta.location.endswith("/informacoes")
    pagina = client_com_arquivo.get("/informacoes").get_data(as_text=True)
    assert mensagem in pagina


# --- Erros HTTP --------------------------------------------------------------


def test_pagina_inexistente_retorna_404(client):
    resposta = client.get("/nao-existe")
    assert resposta.status_code == 404
    assert "Página não encontrada" in resposta.get_data(as_text=True)


def test_metodo_nao_permitido_retorna_405(client_com_arquivo):
    assert client_com_arquivo.post("/grafico/mu-epsilon").status_code == 405


# --- Gráfico dinâmico sem recarregar a página ------------------------------


def test_imagem_dinamica_retorna_png_sem_cache(client_com_arquivo):
    resposta = client_com_arquivo.get(
        "/grafico/rl-espessura-dinamica/imagem"
        "?inicio_slider=1&fim_slider=4&espessura_amostra=2.5"
    )
    assert resposta.status_code == 200
    assert resposta.mimetype == "image/png"
    assert resposta.data.startswith(b"\x89PNG")
    assert resposta.headers["Cache-Control"] == "no-store"


def test_imagem_dinamica_muda_com_a_espessura(client_com_arquivo):
    url = "/grafico/rl-espessura-dinamica/imagem?inicio_slider=1&fim_slider=4"
    imagem_1 = client_com_arquivo.get(url + "&espessura_amostra=1.5").data
    imagem_2 = client_com_arquivo.get(url + "&espessura_amostra=3.5").data
    assert imagem_1 != imagem_2


def test_graficos_e_downloads_nao_gravam_arquivos(
    client_com_arquivo, pasta_static
):
    for url in (
        "/grafico/mu-epsilon/imagem",
        "/grafico/mu-epsilon/baixar-dados",
        "/grafico/rl-espessura-fixa/imagem",
        "/grafico/rl-espessura-fixa/baixar-dados",
        "/grafico/rl-espessura-variavel/imagem?inicio=1&fim=3&passo=1",
        "/grafico/rl-espessura-variavel/baixar-dados?inicio=1&fim=3&passo=1",
        "/grafico/rl-espessura-dinamica/imagem"
        "?inicio_slider=1&fim_slider=4&espessura_amostra=2",
        "/grafico/rl-espessura-dinamica/baixar-dados?espessura_amostra=2",
    ):
        assert client_com_arquivo.get(url).status_code == 200, url
    # Só o arquivo de dados do envio fica em disco (o CSV é apagado)
    arquivos = list((pasta_static / "dados").iterdir())
    assert len(arquivos) == 1
    assert arquivos[0].suffix == ".txt"
    assert not (pasta_static / "images").exists()
    assert not (pasta_static / "files" / "saidas").exists()


@pytest.mark.parametrize(
    "consulta",
    [
        "inicio_slider=4&fim_slider=1&espessura_amostra=2",
        "inicio_slider=1&fim_slider=4&espessura_amostra=abc",
        "fim_slider=4&espessura_amostra=2",
    ],
)
def test_imagem_dinamica_com_parametros_invalidos(
    client_com_arquivo, consulta
):
    resposta = client_com_arquivo.get(
        "/grafico/rl-espessura-dinamica/imagem?" + consulta
    )
    assert resposta.status_code == 400
    assert resposta.mimetype == "text/plain"


def test_imagem_dinamica_sem_arquivo_redireciona(client):
    resposta = client.get(
        "/grafico/rl-espessura-dinamica/imagem"
        "?inicio_slider=1&fim_slider=4&espessura_amostra=2"
    )
    assert resposta.status_code == 302


def test_pagina_dinamica_carrega_script_e_urls(client_com_arquivo):
    html = client_com_arquivo.get(
        "/grafico/rl-espessura-dinamica?inicio_slider=1&fim_slider=4"
    ).get_data(as_text=True)
    assert "js/grafico_dinamico.js" in html
    assert 'data-url-imagem="/grafico/rl-espessura-dinamica/imagem"' in html
    assert 'data-espessura-maxima="100"' in html
    assert 'onchange="this.form.submit()"' not in html


# --- Segurança --------------------------------------------------------------


def test_cabecalhos_de_seguranca(client):
    resposta = client.get("/")
    assert resposta.headers["X-Content-Type-Options"] == "nosniff"
    assert resposta.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in resposta.headers["Content-Security-Policy"]
    assert "Referrer-Policy" in resposta.headers


def test_cookie_de_sessao(client_com_arquivo, app):
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True


def test_cookie_seguro_configuravel(monkeypatch, pasta_static):
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "1")
    assert create_app({"SECRET_KEY": "x"}).config["SESSION_COOKIE_SECURE"]


# --- Espessura inválida no arquivo ------------------------------------------


@pytest.fixture
def client_com_espessura_zero(client, conteudo_csv_exemplo):
    conteudo = conteudo_csv_exemplo.replace(
        b"Sample Thickness:, 2.300000 mm", b"Sample Thickness:, 0.000000 mm"
    )
    assert enviar_csv(client, conteudo).status_code == 302
    return client


def test_informacoes_avisa_espessura_invalida(client_com_espessura_zero):
    html = client_com_espessura_zero.get("/informacoes").get_data(as_text=True)
    assert "(inválida)" in html
    assert "fora" in html
    assert "gráfico R.L. espessura fixa" not in html


def test_grafico_fixo_recusa_espessura_invalida(client_com_espessura_zero):
    resposta = client_com_espessura_zero.get("/grafico/rl-espessura-fixa")
    assert resposta.status_code == 302
    assert resposta.location.endswith("/informacoes")
    imagem = client_com_espessura_zero.get("/grafico/rl-espessura-fixa/imagem")
    assert imagem.status_code == 400
    download = client_com_espessura_zero.get(
        "/grafico/rl-espessura-fixa/baixar-dados"
    )
    assert download.status_code == 302


# --- Resolução das imagens (telas de alta densidade) ------------------------


@pytest.mark.parametrize(
    "escala, tamanho",
    [
        ("1", (1000, 500)),
        ("1.5", (1500, 750)),
        ("2", (1000, 500)),  # escala não oferecida volta para 1x
        ("abc", (1000, 500)),
    ],
)
def test_imagem_na_escala_pedida(client_com_arquivo, escala, tamanho):
    from PIL import Image

    resposta = client_com_arquivo.get(
        f"/grafico/rl-espessura-fixa/imagem?escala={escala}"
    )
    assert resposta.status_code == 200
    assert Image.open(io.BytesIO(resposta.data)).size == tamanho


def test_paginas_oferecem_srcset(client_com_arquivo):
    html = client_com_arquivo.get(
        "/grafico/rl-espessura-variavel?inicio=1&fim=3&passo=1"
    ).get_data(as_text=True)
    srcset = re.search(r'srcset="([^"]+)"', html).group(1)
    assert srcset.count("escala=") == 2
    assert srcset.endswith(" 1.5x")
    assert "inicio=1.0" in srcset


def test_env_lido_da_raiz_do_projeto(monkeypatch, tmp_path, pasta_static):
    """O .env da raiz é lido mesmo com outro diretório de trabalho."""
    import src.app as modulo_app

    (tmp_path / "projeto").mkdir()
    (tmp_path / "projeto" / ".env").write_text("VARIAVEL_TESTE_ENV=lida\n")
    (tmp_path / "outro").mkdir()
    monkeypatch.chdir(tmp_path / "outro")
    monkeypatch.delenv("VARIAVEL_TESTE_ENV", raising=False)
    monkeypatch.setattr(modulo_app, "PASTA_PROJETO", tmp_path / "projeto")
    modulo_app.create_app({"SECRET_KEY": "x"})
    assert os.environ["VARIAVEL_TESTE_ENV"] == "lida"
    monkeypatch.delenv("VARIAVEL_TESTE_ENV")
