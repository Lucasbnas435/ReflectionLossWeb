import pytest

from src.utils.espessuras import gerar_espessuras, quantidade_espessuras


@pytest.mark.parametrize(
    "inicio, fim, passo, esperado",
    [
        (1, 3, 1, [1.0, 2.0, 3.0]),
        (1, 2.5, 1, [1.0, 2.0, 2.5]),
        (0.1, 0.5, 0.1, [0.1, 0.2, 0.3, 0.4, 0.5]),
        (1, 2, 0.25, [1.0, 1.25, 1.5, 1.75, 2.0]),
        (2.3, 2.4, 1, [2.3, 2.4]),
        (1.5, 1.8, 0.3, [1.5, 1.8]),
    ],
)
def test_gerar_espessuras_inclui_a_final(inicio, fim, passo, esperado):
    assert gerar_espessuras(inicio, fim, passo) == esperado
    assert quantidade_espessuras(inicio, fim, passo) == len(esperado)


def test_quantidade_em_faixa_grande():
    assert quantidade_espessuras(0.1, 90, 0.01) == 8991
