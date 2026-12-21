"""
Fonte única dos caminhos de arquivos usados pela aplicação.

Por padrão, tudo fica dentro de ``src/static``, a mesma pasta servida pelo Flask.
A variável de ambiente ``STATIC_FOLDER_PATH`` é opcional e permite apontar para
outra pasta (usada, por exemplo, nos testes); caminhos relativos partem de
``src/``.
"""

import os
from pathlib import Path

PASTA_SRC = Path(__file__).resolve().parent.parent
PASTA_STATIC_PADRAO = PASTA_SRC / "static"

SUBPASTAS_GERADAS = (
    "files/csv_enviado",
    "files/txt_gerado",
    "files/saidas",
    "files/zip_gerado",
    "images/graficos_gerados",
)


def pasta_static() -> Path:
    """
    Pasta "static" da aplicação. Um caminho relativo em STATIC_FOLDER_PATH é
    resolvido a partir de ``src/`` (como o Flask faz com ``static_folder``),
    e não do diretório em que o servidor foi iniciado.
    """
    caminho = os.getenv("STATIC_FOLDER_PATH")
    if not caminho:
        return PASTA_STATIC_PADRAO
    caminho = Path(caminho)
    return caminho if caminho.is_absolute() else PASTA_SRC / caminho


def garantir_pastas() -> None:
    """Cria as pastas de arquivos gerados, caso ainda não existam."""
    for subpasta in SUBPASTAS_GERADAS:
        (pasta_static() / subpasta).mkdir(parents=True, exist_ok=True)


def caminho_arquivo_exemplo() -> Path:
    return pasta_static() / "files" / "exemplos" / "exemplo.csv"


def caminho_csv_enviado(identificador_arquivo: str) -> Path:
    return (
        pasta_static() / "files" / "csv_enviado" / f"{identificador_arquivo}.csv"
    )


def caminho_txt_gerado(identificador_arquivo: str) -> Path:
    return (
        pasta_static()
        / "files"
        / "txt_gerado"
        / f"mm_{identificador_arquivo}.txt"
    )


def pasta_saidas(identificador_arquivo: str) -> Path:
    pasta = pasta_static() / "files" / "saidas" / f"saidas_{identificador_arquivo}"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def pasta_zip() -> Path:
    return pasta_static() / "files" / "zip_gerado"


def pasta_graficos_gerados() -> Path:
    return pasta_static() / "images" / "graficos_gerados"
