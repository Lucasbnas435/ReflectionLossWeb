from flask import Blueprint, current_app, render_template, send_from_directory

from src.controllers.sessao import informacoes_arquivo, requer_arquivo_enviado
from src.utils.validacao import ESPESSURA_MAXIMA_MM, MAXIMO_CURVAS

paginas_bp = Blueprint("paginas", __name__)


@paginas_bp.route("/")
def home():
    return render_template("home.html")


@paginas_bp.route("/informacoes")
@requer_arquivo_enviado
def informacoes():
    return render_template(
        "tela_informacoes.html",
        **informacoes_arquivo(),
        espessura_maxima=f"{ESPESSURA_MAXIMA_MM:g}",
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
