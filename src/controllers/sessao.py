"""
Acesso centralizado à sessão do usuário.

A sessão guarda apenas o identificador do arquivo enviado e os metadados
exibidos na tela de informações; os caminhos são derivados do identificador.
"""

from functools import wraps

from flask import flash, redirect, session, url_for

from src.models.dados_vna import DadosVna
from src.utils.caminhos import caminho_txt_gerado

CHAVE_IDENTIFICADOR = "identificador_arquivo"


def salvar_arquivo_na_sessao(nome_arquivo_csv: str, dados_vna: DadosVna):
    session.clear()
    session.update(
        {
            CHAVE_IDENTIFICADOR: dados_vna.identificador_arquivo,
            "nome_arquivo_csv": nome_arquivo_csv,
            "frequencia_corte": dados_vna.frequencia_corte,
            "unidade_frequencia": dados_vna.unidade_frequencia,
            "comprimento_suporte_amostra": dados_vna.comprimento_suporte_amostra,
            "distancia_amostra": dados_vna.distancia_amostra,
            "espessura_amostra": dados_vna.espessura_amostra,
            "ifbw": dados_vna.ifbw,
            "power": dados_vna.power,
            "nome_banda": dados_vna.nome_banda,
        }
    )


def informacoes_arquivo() -> dict:
    """Metadados do arquivo enviado, para a tela de informações."""
    return {
        "nome_arquivo_csv": session.get("nome_arquivo_csv", ""),
        "frequencia_corte": session.get("frequencia_corte", ""),
        "unidade_frequencia": session.get("unidade_frequencia", ""),
        "comprimento_suporte_amostra": session.get(
            "comprimento_suporte_amostra", ""
        ),
        "distancia_amostra": session.get("distancia_amostra", ""),
        "espessura_amostra": session.get("espessura_amostra", ""),
        "ifbw": session.get("ifbw", ""),
        "power": session.get("power", ""),
        "nome_banda": session.get("nome_banda", ""),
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
            "Os dados do arquivo enviado expiraram. Envie o arquivo novamente.",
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
