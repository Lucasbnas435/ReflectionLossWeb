import pytest

from src.models.grafico_mu_epsilon import GraficoMuEpsilon


@pytest.fixture
def sample_txt(tmp_path):
    """Cria um arquivo .txt com dados simulados de frequência, epsilon e mu."""
    txt_path = tmp_path / "sample.txt"
    txt_content = (
        "8.0\t2.1\t0.3\t1.2\t0.2\n"
        "9.0\t2.3\t0.4\t1.3\t0.3\n"
        "10.0\t2.5\t0.5\t1.4\t0.4\n"
    )
    txt_path.write_text(txt_content)
    return str(txt_path)


def test_ler_dados_arquivo_txt(sample_txt):
    """Testa a leitura de dados do arquivo txt."""
    grafico = GraficoMuEpsilon(
        nome_arquivo_csv="teste.csv",
        caminho_arquivo_txt=sample_txt,
        unidade_frequencia="GHz",
        identificador_arquivo="123",
    )
    dados = grafico._ler_dados_arquivo_txt()
    assert dados.shape == (3, 5)
    assert dados[0, 1] == 2.1  # e'
    assert dados[-1, 4] == 0.4  # u''


def test_gerar_png(sample_txt):
    """Testa a geração do gráfico em memória."""
    grafico = GraficoMuEpsilon(
        nome_arquivo_csv="teste.csv",
        caminho_arquivo_txt=sample_txt,
        unidade_frequencia="GHz",
        identificador_arquivo="abc123",
    )
    assert grafico.gerar_png().startswith(b"\x89PNG")


def test_gerar_download(sample_txt):
    grafico = GraficoMuEpsilon(
        nome_arquivo_csv="teste.csv",
        caminho_arquivo_txt=sample_txt,
        unidade_frequencia="GHz",
        identificador_arquivo="xyz789",
    )
    arquivo = grafico.gerar_download()
    assert arquivo.nome == "mu_epsilon_xyz789.txt"
    conteudo = arquivo.conteudo.decode("utf-8")
    assert conteudo.splitlines()[0] == "F(GHz)\te'\te''\tmu'\tmu''"
    assert conteudo.splitlines()[1] == "8.0\t2.1\t0.3\t1.2\t0.2"
