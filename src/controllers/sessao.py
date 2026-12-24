"""
Acesso centralizado à sessão do usuário.

A sessão guarda apenas o identificador do arquivo enviado e os metadados
exibidos na tela de informações; os caminhos são derivados do identificador.
"""

from functools import wraps

from flask import flash, redirect, session, url_for

from src.models.dados_vna import MetadadosVna
from src.utils.caminhos import caminho_txt_gerado

CHAVE_IDENTIFICADOR = "identificador_arquivo"

# Metadados lidos do arquivo do VNA (atributos de MetadadosVna com o mesmo
# nome), exibidos na tela de informações
CAMPOS_METADADOS = (
    "frequencia_corte",
    "unidade_frequencia",
    "comprimento_suporte_amostra",
    "distancia_amostra",
    "espessura_amostra",
    "ifbw",
    "power",
    "nome_banda",
)


def salvar_arquivo_na_sessao(
    nome_arquivo_csv: str, identificador_arquivo: str, metadados: MetadadosVna
) -> None:
    """Substitui a sessão pelos dados do arquivo recém-enviado."""
    session.clear()
    session[CHAVE_IDENTIFICADOR] = identificador_arquivo
    session["nome_arquivo_csv"] = nome_arquivo_csv
    for campo in CAMPOS_METADADOS:
        session[campo] = getattr(metadados, campo)


def informacoes_arquivo() -> dict:
    """Nome e metadados do arquivo enviado, para a tela de informações."""
    return {
        campo: session.get(campo, "")
        for campo in ("nome_arquivo_csv", *CAMPOS_METADADOS)
    }


def identificador_arquivo() -> str:
    return session.get(CHAVE_IDENTIFICADOR, "")


def espessura_amostra_csv() -> float:
    """Espessura da amostra informada no cabeçalho do arquivo do VNA."""
    return float(session.get("espessura_amostra", 1.0))


def argumentos_grafico() -> dict:
    """Argumentos comuns para construir qualquer gráfico do arquivo enviado."""
    identificador = identificador_arquivo()
    return {
        "nome_arquivo_csv": session.get("nome_arquivo_csv", ""),
        "caminho_arquivo_txt": str(caminho_txt_gerado(identificador)),
        "unidade_frequencia": session.get("unidade_frequencia", ""),
        "identificador_arquivo": identificador,
    }


def arquivo_enviado_disponivel() -> bool:
    """Indica se há um arquivo enviado na sessão cujos dados ainda existem."""
    identificador = identificador_arquivo()
    return bool(identificador) and caminho_txt_gerado(identificador).exists()


def redirecionar_para_envio():
    if identificador_arquivo():
        flash(
            "Os dados do arquivo enviado expiraram. "
            "Envie o arquivo novamente.",
            "erro",
        )
    else:
        flash("Envie um arquivo CSV do VNA para começar.", "erro")
    return redirect(url_for("arquivo.enviar_arquivo"))


def requer_arquivo_enviado(view):
    """Redireciona para o envio de arquivo quando não há arquivo na sessão."""

    @wraps(view)
    def view_protegida(*args, **kwargs):
        if not arquivo_enviado_disponivel():
            return redirecionar_para_envio()
        return view(*args, **kwargs)

    return view_protegida
