"""Validação dos parâmetros numéricos informados pelo usuário."""

import math
from collections.abc import Mapping
from typing import Any

from src.exceptions import ParametroInvalidoError
from src.utils.espessuras import quantidade_espessuras

ESPESSURA_MAXIMA_MM = 100.0
MAXIMO_CURVAS = 50


def ler_numero(
    origem: Mapping[str, Any],
    nome: str,
    rotulo: str,
    padrao: float | None = None,
) -> float:
    """
    Converte o campo ``nome`` de ``origem`` (ex.: ``request.args``) em float
    finito. Aceita vírgula decimal.

    Args:
        origem: Valores enviados pelo usuário.
        nome: Nome do campo.
        rotulo: Nome do campo exibido nas mensagens de erro.
        padrao: Valor usado quando o campo está ausente ou vazio; se ``None``,
            o campo é obrigatório.

    Raises:
        ParametroInvalidoError: Se o campo faltar ou não for um número finito.
    """
    valor = origem.get(nome)
    if valor is None or str(valor).strip() == "":
        if padrao is None:
            raise ParametroInvalidoError(f"Informe o campo “{rotulo}”.")
        return padrao
    try:
        numero = float(str(valor).replace(",", "."))
    except ValueError:
        raise ParametroInvalidoError(
            f"O campo “{rotulo}” deve ser um número."
        ) from None
    if not math.isfinite(numero):
        raise ParametroInvalidoError(
            f"O campo “{rotulo}” deve ser um número finito."
        )
    return numero


def validar_espessura(espessura: float, rotulo: str) -> None:
    """Exige espessura maior que 0 e no máximo ``ESPESSURA_MAXIMA_MM``."""
    if not 0 < espessura <= ESPESSURA_MAXIMA_MM:
        raise ParametroInvalidoError(
            f"“{rotulo}” deve ser maior que 0 e no máximo "
            f"{ESPESSURA_MAXIMA_MM:g} mm."
        )


def validar_faixa(
    inicio: float, fim: float, rotulo_inicio: str, rotulo_fim: str
) -> None:
    """Exige duas espessuras válidas, com ``inicio`` menor que ``fim``."""
    validar_espessura(inicio, rotulo_inicio)
    validar_espessura(fim, rotulo_fim)
    if inicio >= fim:
        raise ParametroInvalidoError(
            f"“{rotulo_inicio}” deve ser menor que “{rotulo_fim}”."
        )


def validar_faixa_variavel(inicio: float, fim: float, passo: float) -> None:
    """
    Valida a faixa do gráfico de espessura variável: faixa válida, passo
    positivo e no máximo ``MAXIMO_CURVAS`` curvas.
    """
    validar_faixa(inicio, fim, "Espessura inicial", "Espessura final")
    if passo <= 0:
        raise ParametroInvalidoError("“Variação” deve ser maior que 0.")
    quantidade_curvas = quantidade_espessuras(inicio, fim, passo)
    if quantidade_curvas > MAXIMO_CURVAS:
        raise ParametroInvalidoError(
            f"A faixa escolhida gera {quantidade_curvas} curvas; o máximo é "
            f"{MAXIMO_CURVAS}. Aumente a variação ou reduza a faixa."
        )
