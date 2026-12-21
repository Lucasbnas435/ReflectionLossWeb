import logging

from flask import Flask, flash, redirect, render_template, url_for

from src.exceptions import ArquivoVnaInvalidoError, ParametroInvalidoError

logger = logging.getLogger(__name__)


def registrar_tratadores_erro(app: Flask) -> None:
    @app.errorhandler(ArquivoVnaInvalidoError)
    def arquivo_invalido(erro):
        logger.warning("Arquivo enviado inválido: %s", erro)
        return render_template("tela_erro.html", detalhe=str(erro)), 400

    @app.errorhandler(ParametroInvalidoError)
    def parametro_invalido(erro):
        logger.info("Parâmetro inválido: %s", erro)
        flash(str(erro), "erro")
        return redirect(url_for("paginas.informacoes"))

    @app.errorhandler(Exception)
    def erro_inesperado(erro):
        logger.exception("Ocorreu um erro: %s", erro)
        return render_template("tela_erro.html"), 500
