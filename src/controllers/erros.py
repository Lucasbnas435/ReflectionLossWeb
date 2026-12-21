import logging

from flask import Flask, render_template

from src.exceptions import ArquivoVnaInvalidoError

logger = logging.getLogger(__name__)


def registrar_tratadores_erro(app: Flask) -> None:
    @app.errorhandler(ArquivoVnaInvalidoError)
    def arquivo_invalido(erro):
        logger.warning("Arquivo enviado inválido: %s", erro)
        return render_template("tela_erro.html", detalhe=str(erro)), 400

    @app.errorhandler(Exception)
    def erro_inesperado(erro):
        logger.exception("Ocorreu um erro: %s", erro)
        return render_template("tela_erro.html"), 500
