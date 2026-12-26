"""
Acesso centralizado à sessão do usuário.

A sessão guarda apenas o identificador do arquivo enviado e os metadados
exibidos na tela de informações; os caminhos são derivados do identificador.
"""

from collections.abc import Callable
from functools import wraps
from typing import Any, ParamSpec, TypedDict

from flask import flash, redirect, session, url_for
from flask.typing import ResponseReturnValue
from flask_babel import gettext as _
from werkzeug.wrappers import Response

from src.models.dados_vna import MetadadosVna
from src.utils.caminhos import caminho_txt_gerado

CHAVE_IDENTIFICADOR = "identificador_arquivo"

P = ParamSpec("P")


class ArgumentosGrafico(TypedDict):
    """Argumentos comuns aos construtores das classes de gráfico."""

    nome_arquivo_csv: str
    caminho_arquivo_txt: str
    unidade_frequencia: str
    identificador_arquivo: str


# Metadados lidos do arquivo do VNA (atributos de MetadadosVna com o mesmo
# nome), exibidos na tela de informações
CAMPOS_METADADOS = (
    "frequencia_corte",
    "unidade_frequencia",
    "comprimento_suporte_amostra",
    "distancia_amostra",
    "espessura_amostra",
    "ifbw",
    "power",
    "banda",
)


def salvar_arquivo_na_sessao(
    nome_arquivo_csv: str, identificador_arquivo: str, metadados: MetadadosVna
) -> None:
    """Substitui a sessão pelos dados do arquivo recém-enviado."""
    session.clear()
    session[CHAVE_IDENTIFICADOR] = identificador_arquivo
    session["nome_arquivo_csv"] = nome_arquivo_csv
    for campo in CAMPOS_METADADOS:
        session[campo] = getattr(metadados, campo)


def informacoes_arquivo() -> dict[str, Any]:
    """Nome e metadados do arquivo enviado, para a tela de informações."""
    return {
        campo: session.get(campo, "")
        for campo in ("nome_arquivo_csv", *CAMPOS_METADADOS)
    }


def identificador_arquivo() -> str:
    """Identificador do arquivo enviado nesta sessão ("" se não houver)."""
    return str(session.get(CHAVE_IDENTIFICADOR, ""))


def espessura_amostra_csv() -> float:
    """Espessura da amostra informada no cabeçalho do arquivo do VNA."""
    return float(session.get("espessura_amostra", 1.0))


def argumentos_grafico() -> ArgumentosGrafico:
    """Argumentos comuns para construir qualquer gráfico do arquivo enviado."""
    identificador = identificador_arquivo()
    return {
        "nome_arquivo_csv": str(session.get("nome_arquivo_csv", "")),
        "caminho_arquivo_txt": str(caminho_txt_gerado(identificador)),
        "unidade_frequencia": str(session.get("unidade_frequencia", "")),
        "identificador_arquivo": identificador,
    }


def arquivo_enviado_disponivel() -> bool:
    """Indica se há um arquivo enviado na sessão cujos dados ainda existem."""
    identificador = identificador_arquivo()
    return bool(identificador) and caminho_txt_gerado(identificador).exists()


def redirecionar_para_envio() -> Response:
    """Volta para a página de envio, explicando por que o arquivo falta."""
    if identificador_arquivo():
        flash(
            _(
                "Os dados do arquivo enviado expiraram. "
                "Envie o arquivo novamente."
            ),
            "erro",
        )
    else:
        flash(_("Envie um arquivo CSV do VNA para começar."), "erro")
    return redirect(url_for("arquivo.enviar_arquivo"))


def requer_arquivo_enviado(
    view: Callable[P, ResponseReturnValue],
) -> Callable[P, ResponseReturnValue]:
    """Redireciona para o envio de arquivo quando não há arquivo na sessão."""

    @wraps(view)
    def view_protegida(
        *args: P.args, **kwargs: P.kwargs
    ) -> ResponseReturnValue:
        if not arquivo_enviado_disponivel():
            return redirecionar_para_envio()
        return view(*args, **kwargs)

    return view_protegida
