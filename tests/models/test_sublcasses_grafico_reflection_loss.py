import pytest

from src.models.grafico_espessura_dinamica import GraficoEspessuraDinamica
from src.models.grafico_espessura_fixa import GraficoEspessuraFixa
from src.models.grafico_espessura_variavel import GraficoEspessuraVariavel


# Simula conteúdo de um arquivo .txt real (mockado)
@pytest.fixture
def sample_txt(tmp_path):
    txt_path = tmp_path / "sample.txt"
    txt_content = (
        "8.0\t2.1\t0.3\t1.2\t0.2\n"
        "9.0\t2.3\t0.4\t1.3\t0.3\n"
        "10.0\t2.5\t0.5\t1.4\t0.4\n"
    )
    txt_path.write_text(txt_content)
    return str(txt_path)


# Lista de classes derivadas de GraficoReflectionLoss
@pytest.mark.parametrize(
    "GraficoClass,extra_args",
    [
        (GraficoEspessuraFixa, {"espessura_amostra": 2.5}),
        (
            GraficoEspessuraDinamica,
            {"espessura_amostra": 1.5, "inicio_slider": 1, "fim_slider": 3},
        ),
        (GraficoEspessuraVariavel, {"inicio": 1, "fim": 3, "passo": 0.5}),
    ],
)
class TestSubclassesGraficoReflectionLoss:
    """Testes para as subclasses de GraficoReflectionLoss."""

    def test_gerar_png(self, GraficoClass, extra_args, sample_txt):
        """Testa a geração do gráfico em memória."""
        grafico = GraficoClass(
            nome_arquivo_csv="teste.csv",
            caminho_arquivo_txt=sample_txt,
            unidade_frequencia="GHz",
            identificador_arquivo="abc123",
            **extra_args,
        )
        assert grafico.gerar_png().startswith(b"\x89PNG")

    def test_gerar_download(self, GraficoClass, extra_args, sample_txt):
        grafico = GraficoClass(
            nome_arquivo_csv="teste.csv",
            caminho_arquivo_txt=sample_txt,
            unidade_frequencia="GHz",
            identificador_arquivo="xyz789",
            **extra_args,
        )
        arquivo = grafico.gerar_download()
        assert arquivo.conteudo
        assert arquivo.nome


def _figura_variavel(sample_txt, inicio, fim, passo):
    grafico = GraficoEspessuraVariavel(
        nome_arquivo_csv="teste.csv",
        caminho_arquivo_txt=sample_txt,
        unidade_frequencia="GHz",
        identificador_arquivo="cores",
        inicio=inicio,
        fim=fim,
        passo=passo,
    )
    fig, _ = grafico._criar_figura_curvas(
        grafico._ler_dados_arquivo_txt(), grafico._espessuras()
    )
    return fig.axes[0]


def test_ate_dez_curvas_usa_cores_e_legenda_padrao(sample_txt):
    import matplotlib as mpl

    ax = _figura_variavel(sample_txt, 1, 10, 1)
    cores_padrao = mpl.rcParams["axes.prop_cycle"].by_key()["color"]
    assert [linha.get_color() for linha in ax.get_lines()] == cores_padrao[:10]
    assert ax.get_legend()._ncols == 1


def test_mais_de_dez_curvas_usa_degrade_e_legenda_em_colunas(sample_txt):
    ax = _figura_variavel(sample_txt, 1, 20, 1)
    cores = [tuple(linha.get_color()) for linha in ax.get_lines()]
    assert len(set(cores)) == 20
    assert ax.get_legend()._ncols == 2


@pytest.mark.parametrize(
    "nome_csv, esperado",
    [
        ("ferrocarbonila70.csv", "ferrocarbonila70_rl_2.5mm.txt"),
        ("Amostra 1 (final).csv", "Amostra_1_final_rl_2.5mm.txt"),
        ("../../etc.csv", "etc_rl_2.5mm.txt"),
        (".csv", "amostra_rl_2.5mm.txt"),
    ],
)
def test_nome_do_download_usa_o_nome_do_csv(sample_txt, nome_csv, esperado):
    grafico = GraficoEspessuraFixa(
        nome_arquivo_csv=nome_csv,
        caminho_arquivo_txt=sample_txt,
        unidade_frequencia="GHz",
        identificador_arquivo="id",
        espessura_amostra=2.5,
    )
    assert grafico.gerar_download().nome == esperado
