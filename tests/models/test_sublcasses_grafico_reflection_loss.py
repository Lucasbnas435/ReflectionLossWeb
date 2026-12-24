import os

import pytest

from src.models.grafico_espessura_dinamica import GraficoEspessuraDinamica
from src.models.grafico_espessura_fixa import GraficoEspessuraFixa
from src.models.grafico_espessura_variavel import GraficoEspessuraVariavel


@pytest.fixture(autouse=True)
def setup_env(monkeypatch, tmp_path):
    base_path = tmp_path / "static_test"
    (base_path / "images" / "graficos_gerados").mkdir(parents=True)
    (base_path / "files" / "saidas").mkdir(parents=True)
    monkeypatch.setenv("STATIC_FOLDER_PATH", str(base_path))
    return str(base_path)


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

    def test_plotar_grafico(
        self,
        GraficoClass,
        extra_args,
        sample_txt,
        setup_env,
    ):
        """Testa geração do gráfico (plotar_grafico)."""
        grafico = GraficoClass(
            nome_arquivo_csv="teste.csv",
            caminho_arquivo_txt=sample_txt,
            unidade_frequencia="GHz",
            identificador_arquivo="abc123",
            **extra_args,
        )

        result = grafico.plotar_grafico()
        assert result["caminho_imagem"].endswith(".png")
        assert os.path.exists(result["caminho_imagem"])
        assert "timestamp" in result

    def test_baixar_dados_grafico(
        self, GraficoClass, extra_args, sample_txt, setup_env
    ):
        grafico = GraficoClass(
            nome_arquivo_csv="teste.csv",
            caminho_arquivo_txt=sample_txt,
            unidade_frequencia="GHz",
            identificador_arquivo="xyz789",
            **extra_args,
        )
        path_saida = grafico.baixar_dados_grafico()
        assert os.path.exists(path_saida)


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
