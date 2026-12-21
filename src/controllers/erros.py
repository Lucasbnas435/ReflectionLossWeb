import logging

from flask import Flask, flash, redirect, render_template, url_for
from flask_wtf.csrf import CSRFError
from werkzeug.exceptions import HTTPException

from src.exceptions import ArquivoVnaInvalidoError, ParametroInvalidoError

logger = logging.getLogger(__name__)

TITULOS_ERRO_HTTP = {
    404: "Página não encontrada",
    405: "Método não permitido para esta página",
    413: "O arquivo enviado é grande demais",
}


def registrar_tratadores_erro(app: Flask) -> None:
    @app.errorhandler(ArquivoVnaInvalidoError)
    def arquivo_invalido(erro):
        logger.warning("Arquivo enviado inválido: %s", erro)
        return (
            render_template(
                "tela_erro.html", detalhe=str(erro), mostrar_instrucoes=True
            ),
            400,
        )

    @app.errorhandler(ParametroInvalidoError)
    def parametro_invalido(erro):
        logger.info("Parâmetro inválido: %s", erro)
        flash(str(erro), "erro")
        return redirect(url_for("paginas.informacoes"))

    @app.errorhandler(CSRFError)
    def formulario_expirado(erro):
        logger.info("Falha na verificação CSRF: %s", erro.description)
        flash(
            "O formulário expirou. Selecione o arquivo e envie novamente.",
            "erro",
        )
        return redirect(url_for("arquivo.enviar_arquivo"))

    @app.errorhandler(HTTPException)
    def erro_http(erro: HTTPException):
        logger.info("Erro HTTP %s em requisição: %s", erro.code, erro)
        titulo = TITULOS_ERRO_HTTP.get(erro.code, erro.name)
        return render_template("tela_erro.html", titulo=titulo), erro.code

    @app.errorhandler(Exception)
    def erro_inesperado(erro):
        logger.exception("Erro inesperado: %s", erro)
        return (
            render_template(
                "tela_erro.html",
                titulo="Ocorreu um erro inesperado",
                detalhe="Tente novamente. Se o problema persistir, "
                "envie o arquivo outra vez.",
            ),
            500,
        )
