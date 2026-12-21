from flask import Blueprint, render_template

from src.controllers.sessao import informacoes_arquivo, requer_arquivo_enviado

paginas_bp = Blueprint("paginas", __name__)


@paginas_bp.route("/")
def home():
    return render_template("home.html")


@paginas_bp.route("/informacoes")
@requer_arquivo_enviado
def informacoes():
    return render_template("tela_informacoes.html", **informacoes_arquivo())


@paginas_bp.route("/sobre")
def sobre():
    return render_template("sobre.html")
