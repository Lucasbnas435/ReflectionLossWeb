"""Páginas gerais do site: início, informações do arquivo, sobre e ícone."""

from flask import Blueprint, render_template, send_from_directory
from flask.typing import ResponseReturnValue

from src.controllers.sessao import (
    espessura_amostra_csv,
    informacoes_arquivo,
    requer_arquivo_enviado,
)
from src.utils.caminhos import pasta_static
from src.utils.validacao import ESPESSURA_MAXIMA_MM, MAXIMO_CURVAS

paginas_bp = Blueprint("paginas", __name__)


@paginas_bp.route("/")
def home() -> ResponseReturnValue:
    """Página inicial, com o formato esperado do arquivo."""
    return render_template("home.html")


@paginas_bp.route("/informacoes")
@requer_arquivo_enviado
def informacoes() -> ResponseReturnValue:
    """Metadados do arquivo enviado e opções de gráfico."""
    espessura_valida = 0 < espessura_amostra_csv() <= ESPESSURA_MAXIMA_MM
    return render_template(
        "tela_informacoes.html",
        **informacoes_arquivo(),
        espessura_maxima=f"{ESPESSURA_MAXIMA_MM:g}",
        espessura_arquivo_valida=espessura_valida,
        maximo_curvas=MAXIMO_CURVAS,
    )


@paginas_bp.route("/sobre")
def sobre() -> ResponseReturnValue:
    """Apresentação do projeto e dos autores."""
    return render_template("sobre.html")


@paginas_bp.route("/favicon.ico")
def favicon() -> ResponseReturnValue:
    """Ícone pedido automaticamente pelos navegadores em /favicon.ico."""
    return send_from_directory(
        pasta_static() / "images",
        "favicon.ico",
        mimetype="image/vnd.microsoft.icon",
    )
