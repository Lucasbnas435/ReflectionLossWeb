import logging
from flask import Blueprint, send_file

from src.utils.caminhos import caminho_arquivo_exemplo

logger = logging.getLogger(__name__)

baixar_arquivo_exemplo_bp = Blueprint(
    "baixar_arquivo_exemplo", __name__, url_prefix="/arquivo"
)


@baixar_arquivo_exemplo_bp.route(
    "/baixar-arquivo-exemplo", methods=["GET", "POST"]
)
def baixar_arquivo_exemplo():
    logger.info("Retornando arquivo de exemplo.")
    return send_file(
        caminho_arquivo_exemplo(),
        as_attachment=True,
        download_name="exemplo.csv",
    )
