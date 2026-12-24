"""Remoção periódica dos arquivos enviados pelos usuários."""

import logging
import os
import shutil
import time
from pathlib import Path

from src.utils.caminhos import pasta_dados

logger = logging.getLogger(__name__)

IDADE_MAXIMA_PADRAO_HORAS = 24.0


def _idade_maxima_segundos() -> float:
    """Idade máxima configurada (IDADE_MAXIMA_ARQUIVOS_HORAS), em segundos."""
    try:
        horas = float(
            os.getenv("IDADE_MAXIMA_ARQUIVOS_HORAS", IDADE_MAXIMA_PADRAO_HORAS)
        )
    except ValueError:
        horas = IDADE_MAXIMA_PADRAO_HORAS
    return horas * 3600


def _ultima_modificacao(caminho: Path) -> float:
    """Modificação mais recente do arquivo ou de qualquer item da pasta."""
    if caminho.is_file():
        return caminho.stat().st_mtime
    datas = [caminho.stat().st_mtime]
    datas += [item.stat().st_mtime for item in caminho.rglob("*")]
    return max(datas)


def limpar_arquivos_antigos(idade_maxima_segundos: float | None = None) -> int:
    """
    Remove da pasta de dados os arquivos e pastas modificados há mais tempo
    que a idade máxima
    (variável IDADE_MAXIMA_ARQUIVOS_HORAS, padrão 24 h). Retorna quantos
    itens foram removidos.
    """
    if idade_maxima_segundos is None:
        idade_maxima_segundos = _idade_maxima_segundos()
    limite = time.time() - idade_maxima_segundos
    removidos = 0

    pasta = pasta_dados()
    if not pasta.is_dir():
        return 0
    for item in pasta.iterdir():
        if item.name == ".gitkeep":
            continue
        try:
            if _ultima_modificacao(item) >= limite:
                continue
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
            removidos += 1
        except OSError as erro:
            logger.warning("Não foi possível remover %s: %s", item, erro)

    if removidos:
        logger.info(
            "Limpeza removeu %d arquivo(s)/pasta(s) antigos.", removidos
        )
    return removidos
