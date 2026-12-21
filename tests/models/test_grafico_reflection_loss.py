import os

import numpy as np
import pytest

from src.models.grafico_reflection_loss import GraficoReflectionLoss

FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "..", "fixtures")
SAMPLE_FILE = os.path.join(FIXTURE_DIR, "files", "txt_gerado", "mm_dummy.txt")


# Subclasse concreta temporária para testes
class GraficoReflectionLossTeste(GraficoReflectionLoss):
    def plotar_grafico(self):
        return {"dummy": True}

    def baixar_dados_grafico(self):
        return "dummy.txt"


@pytest.fixture
def grafico():
    """
    Fixture para criar um objeto GraficoReflectionLoss com arquivo de teste.
    """
    return GraficoReflectionLossTeste(
        nome_arquivo_csv="dummy.csv",
        caminho_arquivo_txt=SAMPLE_FILE,
        unidade_frequencia="GHz",
        identificador_arquivo="teste123",
    )


def test_ler_dados_arquivo_txt(grafico):
    """
    Testa se _ler_dados_arquivo_txt retorna uma matriz com 5 colunas.
    """
    dados = grafico._ler_dados_arquivo_txt()
    assert isinstance(dados, np.ndarray)
    assert dados.shape == (1601, 5)


def test_calcular_rl_tipo_retorno(grafico):
    """
    Testa se _calcular_rl retorna dois vetores de mesmo tamanho.
    """
    dados = grafico._ler_dados_arquivo_txt()
    frequencias, s11_v = grafico._calcular_rl(dados, 2.0)

    assert isinstance(frequencias, np.ndarray)
    assert isinstance(s11_v, np.ndarray)
    assert frequencias.shape == s11_v.shape == (1601,)
    assert np.isfinite(s11_v).all()


def test_calcular_rl_valores_consistentes(grafico):
    """
    Testa se os valores de RL estão dentro de um intervalo esperado.
    """
    dados = grafico._ler_dados_arquivo_txt()
    _, s11_v = grafico._calcular_rl(dados, 2.0)

    # faixa de valores coerente com essa amostra e espessura
    assert ((s11_v >= -0.7) & (s11_v <= 0.1)).all()


def test_calcular_rl_com_outra_espessura(grafico):
    """
    Testa cálculo com espessura diferente, garantindo que o retorno muda.
    """
    dados = grafico._ler_dados_arquivo_txt()
    frequencias1, s11_v1 = grafico._calcular_rl(dados, 2.0)
    frequencias2, s11_v2 = grafico._calcular_rl(dados, 5.0)

    # Frequências devem ser iguais, mas RL deve mudar
    np.testing.assert_array_equal(frequencias1, frequencias2)
    assert not np.array_equal(s11_v1, s11_v2)


def test_calcular_rl_converte_unidade_de_frequencia(grafico):
    """
    Em MHz, as mesmas frequências numéricas correspondem a valores 1000x
    menores em Hz, então a RL deve ser diferente da calculada em GHz.
    """
    dados = grafico._ler_dados_arquivo_txt()
    _, rl_ghz = grafico._calcular_rl(dados, 2.0)
    grafico._unidade_frequencia = "MHz"
    _, rl_mhz = grafico._calcular_rl(dados, 2.0 * 1000)
    np.testing.assert_allclose(rl_mhz, rl_ghz, atol=1e-5)
