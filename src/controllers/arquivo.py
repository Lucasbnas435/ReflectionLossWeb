"""Envio do arquivo do VNA e download do arquivo de exemplo."""

import logging

from flask import Blueprint, redirect, render_template, send_file, url_for
from flask.typing import ResponseReturnValue

from src.controllers.sessao import salvar_arquivo_na_sessao
from src.forms.upload_file_form import UploadFileForm
from src.models.dados_vna import DadosVna
from src.services.limpeza_service import limpar_arquivos_antigos
from src.utils.caminhos import caminho_arquivo_exemplo, caminho_csv_enviado
from src.utils.gerar_identificador import gerar_identificador

logger = logging.getLogger(__name__)

arquivo_bp = Blueprint("arquivo", __name__)


@arquivo_bp.route("/enviar-arquivo", methods=["GET", "POST"])
def enviar_arquivo() -> ResponseReturnValue:
    """
    Formulário de envio. Um arquivo válido é convertido, os metadados vão
    para a sessão e o usuário segue para a tela de informações; um arquivo
    fora do formato do VNA gera ``ArquivoVnaInvalidoError`` (página de erro).
    """
    form = UploadFileForm()

    if form.validate_on_submit():
        limpar_arquivos_antigos()
        arquivo = form.file.data
        identificador_arquivo = gerar_identificador()
        logger.info(
            "Arquivo %s recebido (identificador %s).",
            arquivo.filename,
            identificador_arquivo,
        )
        arquivo.save(caminho_csv_enviado(identificador_arquivo))

        try:
            metadados = DadosVna(identificador_arquivo).processar()
        finally:
            # Depois da conversão (ou de um erro) o CSV não é mais necessário
            caminho_csv_enviado(identificador_arquivo).unlink(missing_ok=True)

        salvar_arquivo_na_sessao(
            arquivo.filename, identificador_arquivo, metadados
        )
        return redirect(url_for("paginas.informacoes"))
    return render_template("tela_envio_de_arquivo.html", form=form)


@arquivo_bp.route("/arquivo/baixar-arquivo-exemplo")
def baixar_arquivo_exemplo() -> ResponseReturnValue:
    """Download do arquivo real do VNA usado como exemplo."""
    return send_file(
        caminho_arquivo_exemplo(),
        as_attachment=True,
        download_name="exemplo.csv",
    )
