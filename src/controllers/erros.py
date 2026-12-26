"""
Tratamento de erros: arquivo do VNA inválido, parâmetros inválidos,
formulário expirado (CSRF), erros HTTP e erros inesperados.
"""

import logging

from flask import Flask, flash, redirect, render_template, url_for
from flask.typing import ResponseReturnValue
from flask_babel import gettext as _
from flask_babel import lazy_gettext
from flask_wtf.csrf import CSRFError
from werkzeug.exceptions import HTTPException

from src.exceptions import ArquivoVnaInvalidoError, ParametroInvalidoError

logger = logging.getLogger(__name__)

TITULOS_ERRO_HTTP = {
    404: lazy_gettext("Página não encontrada"),
    405: lazy_gettext("Método não permitido para esta página"),
    413: lazy_gettext("O arquivo enviado é grande demais"),
}


def registrar_tratadores_erro(app: Flask) -> None:
    """Registra na aplicação os tratadores de erro do site."""

    @app.errorhandler(ArquivoVnaInvalidoError)
    def arquivo_invalido(erro: ArquivoVnaInvalidoError) -> ResponseReturnValue:
        """Página de erro com o problema encontrado no arquivo (HTTP 400)."""
        logger.warning("Arquivo enviado inválido: %s", erro)
        return (
            render_template(
                "tela_erro.html", detalhe=str(erro), mostrar_instrucoes=True
            ),
            400,
        )

    @app.errorhandler(ParametroInvalidoError)
    def parametro_invalido(
        erro: ParametroInvalidoError,
    ) -> ResponseReturnValue:
        """Volta para a tela de informações com a mensagem do erro."""
        logger.info("Parâmetro inválido: %s", erro)
        flash(str(erro), "erro")
        return redirect(url_for("paginas.informacoes"))

    @app.errorhandler(CSRFError)
    def formulario_expirado(erro: CSRFError) -> ResponseReturnValue:
        """Token CSRF ausente ou expirado: pede para enviar de novo."""
        logger.info("Falha na verificação CSRF: %s", erro.description)
        flash(
            _("O formulário expirou. Selecione o arquivo e envie novamente."),
            "erro",
        )
        return redirect(url_for("arquivo.enviar_arquivo"))

    @app.errorhandler(HTTPException)
    def erro_http(erro: HTTPException) -> ResponseReturnValue:
        """Página de erro mantendo o código HTTP (404, 405, 413...)."""
        codigo = erro.code or 500
        logger.info("Erro HTTP %s em requisição: %s", codigo, erro)
        titulo = str(TITULOS_ERRO_HTTP.get(codigo, erro.name))
        detalhe = None
        if codigo == 413:
            limite_mb = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
            detalhe = _(
                "O limite é de %(limite)s MB; um arquivo do VNA costuma ter "
                "cerca de 80 KB.",
                limite=limite_mb,
            )
        return (
            render_template("tela_erro.html", titulo=titulo, detalhe=detalhe),
            codigo,
        )

    @app.errorhandler(Exception)
    def erro_inesperado(erro: Exception) -> ResponseReturnValue:
        """Registra o erro com traceback e mostra uma página genérica (500)."""
        logger.exception("Erro inesperado: %s", erro)
        return (
            render_template(
                "tela_erro.html",
                titulo=_("Ocorreu um erro inesperado"),
                detalhe=_(
                    "Tente novamente. Se o problema persistir, "
                    "envie o arquivo outra vez."
                ),
            ),
            500,
        )
