import pytest

from src.exceptions import ParametroInvalidoError
from src.utils.validacao import (
    ler_numero,
    validar_espessura,
    validar_faixa,
    validar_faixa_variavel,
)


@pytest.mark.parametrize(
    "valor, esperado", [("1.5", 1.5), ("1,5", 1.5), (" 2 ", 2.0), (3, 3.0)]
)
def test_ler_numero_valido(valor, esperado):
    assert ler_numero({"x": valor}, "x", "X") == esperado


def test_ler_numero_usa_padrao_quando_ausente():
    assert ler_numero({}, "x", "X", padrao=4.0) == 4.0


@pytest.mark.parametrize("valor", ["", "abc", "nan", "inf", None])
def test_ler_numero_invalido(valor):
    with pytest.raises(ParametroInvalidoError):
        ler_numero({"x": valor}, "x", "X")


@pytest.mark.parametrize("espessura", [0, -1, 100.1])
def test_espessura_fora_dos_limites(espessura):
    with pytest.raises(ParametroInvalidoError):
        validar_espessura(espessura, "Espessura")


def test_faixa_com_inicio_maior_que_fim():
    with pytest.raises(ParametroInvalidoError):
        validar_faixa(3, 1, "Início", "Fim")


@pytest.mark.parametrize(
    "inicio, fim, passo", [(1, 3, 0), (1, 3, -1), (0.1, 90, 0.01)]
)
def test_faixa_variavel_invalida(inicio, fim, passo):
    with pytest.raises(ParametroInvalidoError):
        validar_faixa_variavel(inicio, fim, passo)


def test_faixa_variavel_valida():
    validar_faixa_variavel(1, 10, 0.5)
