import logging
import shutil

from src.utils.caminhos import pasta_zip

logger = logging.getLogger(__name__)


def compactar_pasta(
    caminho_pasta_a_compactar: str, nome_arquivo_saida: str
) -> str:
    logger.info(f"Iniciando compactação da pasta {caminho_pasta_a_compactar}")
    caminho_arquivo_saida = str(pasta_zip() / nome_arquivo_saida)

    shutil.make_archive(
        base_name=caminho_arquivo_saida,
        format="zip",
        root_dir=caminho_pasta_a_compactar,
    )
    logger.info("Pasta compactada com sucesso.")
    return f"{caminho_arquivo_saida}.zip"
