"""
Fonte única dos caminhos de arquivos usados pela aplicação.

- ``static/``: apenas arquivos públicos do site (CSS, JS, imagens e o arquivo
  de exemplo). A variável ``STATIC_FOLDER_PATH`` permite apontar para outra
  pasta; caminhos relativos partem de ``src/``.
- Pasta de dados (padrão ``instance/dados`` na raiz do projeto): arquivos
  enviados pelos usuários, fora de ``static/`` para não ficarem acessíveis por
  URL. A variável ``PASTA_DADOS`` permite apontar para outra pasta; caminhos
  relativos partem da raiz do projeto.

Os gráficos e os arquivos para download são gerados em memória, então só o
arquivo de dados de cada envio fica em disco.
"""

import os
from pathlib import Path

PASTA_SRC = Path(__file__).resolve().parent.parent
PASTA_PROJETO = PASTA_SRC.parent
PASTA_STATIC_PADRAO = PASTA_SRC / "static"
PASTA_DADOS_PADRAO = PASTA_PROJETO / "instance" / "dados"


def _caminho_da_variavel(variavel: str, padrao: Path, base: Path) -> Path:
    """
    Caminho definido na variável de ambiente ``variavel`` (relativo a
    ``base``, se não for absoluto) ou ``padrao``, se ela não estiver definida.
    """
    valor = os.getenv(variavel)
    if not valor:
        return padrao
    caminho = Path(valor)
    return caminho if caminho.is_absolute() else base / caminho


def pasta_static() -> Path:
    """
    Pasta "static" da aplicação. Um caminho relativo em STATIC_FOLDER_PATH é
    resolvido a partir de ``src/`` (como o Flask faz com ``static_folder``),
    e não do diretório em que o servidor foi iniciado.
    """
    return _caminho_da_variavel(
        "STATIC_FOLDER_PATH", PASTA_STATIC_PADRAO, PASTA_SRC
    )


def pasta_dados() -> Path:
    """Pasta dos arquivos enviados pelos usuários (fora de ``static/``)."""
    return _caminho_da_variavel(
        "PASTA_DADOS", PASTA_DADOS_PADRAO, PASTA_PROJETO
    )


def garantir_pastas() -> None:
    """Cria a pasta de dados, caso ainda não exista."""
    pasta_dados().mkdir(parents=True, exist_ok=True)


def caminho_arquivo_exemplo() -> Path:
    """Arquivo real do VNA oferecido para download na página de envio."""
    return pasta_static() / "files" / "exemplos" / "exemplo.csv"


def caminho_csv_enviado(identificador_arquivo: str) -> Path:
    """CSV recebido; existe só enquanto é convertido para o arquivo .txt."""
    return pasta_dados() / f"{identificador_arquivo}.csv"


def caminho_txt_gerado(identificador_arquivo: str) -> Path:
    """Arquivo de dados (frequência, e', e'', u', u'') usado pelos gráficos."""
    return pasta_dados() / f"{identificador_arquivo}.txt"
