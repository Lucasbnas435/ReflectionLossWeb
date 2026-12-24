from flask import Blueprint, current_app, render_template, send_from_directory

from src.controllers.sessao import (
    espessura_amostra_csv,
    informacoes_arquivo,
    requer_arquivo_enviado,
)
from src.utils.validacao import ESPESSURA_MAXIMA_MM, MAXIMO_CURVAS

paginas_bp = Blueprint("paginas", __name__)


@paginas_bp.route("/")
def home():
    return render_template("home.html")


@paginas_bp.route("/informacoes")
@requer_arquivo_enviado
def informacoes():
    espessura_valida = 0 < espessura_amostra_csv() <= ESPESSURA_MAXIMA_MM
    return render_template(
        "tela_informacoes.html",
        **informacoes_arquivo(),
        espessura_maxima=f"{ESPESSURA_MAXIMA_MM:g}",
        espessura_arquivo_valida=espessura_valida,
        maximo_curvas=MAXIMO_CURVAS,
    )


@paginas_bp.route("/sobre")
def sobre():
    return render_template("sobre.html")


@paginas_bp.route("/favicon.ico")
def favicon():
    """Ícone pedido automaticamente pelos navegadores em /favicon.ico."""
    return send_from_directory(
        current_app.static_folder + "/images",
        "favicon.ico",
        mimetype="image/vnd.microsoft.icon",
    )
