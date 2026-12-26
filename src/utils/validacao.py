"""Validação dos parâmetros numéricos informados pelo usuário."""

import math
from collections.abc import Mapping
from typing import Any

from flask_babel import gettext as _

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
            raise ParametroInvalidoError(
                _("Informe o campo “%(campo)s”.", campo=rotulo)
            )
        return padrao
    try:
        numero = float(str(valor).replace(",", "."))
    except ValueError:
        raise ParametroInvalidoError(
            _("O campo “%(campo)s” deve ser um número.", campo=rotulo)
        ) from None
    if not math.isfinite(numero):
        raise ParametroInvalidoError(
            _("O campo “%(campo)s” deve ser um número finito.", campo=rotulo)
        )
    return numero


def validar_espessura(espessura: float, rotulo: str) -> None:
    """Exige espessura maior que 0 e no máximo ``ESPESSURA_MAXIMA_MM``."""
    if not 0 < espessura <= ESPESSURA_MAXIMA_MM:
        raise ParametroInvalidoError(
            _(
                "“%(campo)s” deve ser maior que 0 e no máximo %(maximo)s mm.",
                campo=rotulo,
                maximo=format(ESPESSURA_MAXIMA_MM, "g"),
            )
        )


def validar_faixa(
    inicio: float, fim: float, rotulo_inicio: str, rotulo_fim: str
) -> None:
    """Exige duas espessuras válidas, com ``inicio`` menor que ``fim``."""
    validar_espessura(inicio, rotulo_inicio)
    validar_espessura(fim, rotulo_fim)
    if inicio >= fim:
        raise ParametroInvalidoError(
            _(
                "“%(inicio)s” deve ser menor que “%(fim)s”.",
                inicio=rotulo_inicio,
                fim=rotulo_fim,
            )
        )


def validar_faixa_variavel(inicio: float, fim: float, passo: float) -> None:
    """
    Valida a faixa do gráfico de espessura variável: faixa válida, passo
    positivo e no máximo ``MAXIMO_CURVAS`` curvas.
    """
    validar_faixa(inicio, fim, _("Espessura inicial"), _("Espessura final"))
    if passo <= 0:
        raise ParametroInvalidoError(_("“Variação” deve ser maior que 0."))
    quantidade_curvas = quantidade_espessuras(inicio, fim, passo)
    if quantidade_curvas > MAXIMO_CURVAS:
        raise ParametroInvalidoError(
            _(
                "A faixa escolhida gera %(curvas)s curvas; o máximo é "
                "%(maximo)s. Aumente a variação ou reduza a faixa.",
                curvas=quantidade_curvas,
                maximo=MAXIMO_CURVAS,
            )
        )
