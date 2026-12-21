import logging

from flask import Blueprint, redirect, render_template, send_file, url_for

from src.controllers.sessao import salvar_arquivo_na_sessao
from src.exceptions import ArquivoVnaInvalidoError
from src.forms.upload_file_form import UploadFileForm
from src.models.dados_vna import DadosVna
from src.services.limpeza_service import limpar_arquivos_antigos
from src.utils.caminhos import caminho_arquivo_exemplo, caminho_csv_enviado
from src.utils.gerar_identificador import gerar_identificador

logger = logging.getLogger(__name__)

arquivo_bp = Blueprint("arquivo", __name__)


@arquivo_bp.route("/enviar-arquivo", methods=["GET", "POST"])
def enviar_arquivo():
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

        dados_vna = DadosVna(identificador_arquivo=identificador_arquivo)
        try:
            dados_vna.ler_csv()
            dados_vna.gerar_arquivo_txt()
        except ArquivoVnaInvalidoError:
            caminho_csv_enviado(identificador_arquivo).unlink(missing_ok=True)
            raise

        salvar_arquivo_na_sessao(arquivo.filename, dados_vna)
        return redirect(url_for("paginas.informacoes"))
    return render_template("tela_envio_de_arquivo.html", form=form)


@arquivo_bp.route("/arquivo/baixar-arquivo-exemplo", methods=["GET", "POST"])
def baixar_arquivo_exemplo():
    return send_file(
        caminho_arquivo_exemplo(),
        as_attachment=True,
        download_name="exemplo.csv",
    )
