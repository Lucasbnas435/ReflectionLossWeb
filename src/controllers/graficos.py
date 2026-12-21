import logging

from flask import Blueprint, render_template, request, send_file, session

from src.controllers.sessao import (
    arquivo_enviado_disponivel,
    argumentos_grafico,
    espessura_amostra_csv,
    identificador_arquivo,
    redirecionar_para_envio,
)
from src.models.grafico_espessura_dinamica import GraficoEspessuraDinamica
from src.models.grafico_espessura_fixa import GraficoEspessuraFixa
from src.models.grafico_espessura_variavel import GraficoEspessuraVariavel
from src.models.grafico_mu_epsilon import GraficoMuEpsilon
from src.services.zip_service import compactar_pasta
from src.utils.validacao import (
    ler_numero,
    validar_espessura,
    validar_faixa,
    validar_faixa_variavel,
)

logger = logging.getLogger(__name__)

graficos_bp = Blueprint("graficos", __name__, url_prefix="/grafico")


@graficos_bp.before_request
def exigir_arquivo_enviado():
    """Todas as rotas de gráfico dependem de um arquivo já enviado."""
    if not arquivo_enviado_disponivel():
        return redirecionar_para_envio()
    return None


def _ler_faixa_variavel(origem) -> tuple[float, float, float]:
    inicio = ler_numero(origem, "inicio", "Espessura inicial")
    fim = ler_numero(origem, "fim", "Espessura final")
    passo = ler_numero(origem, "passo", "Variação")
    validar_faixa_variavel(inicio, fim, passo)
    return inicio, fim, passo


# --- Permeabilidade (mu) e permissividade (epsilon) -------------------------


@graficos_bp.route("/mu-epsilon", methods=["GET", "POST"])
def plotar_mu_epsilon():
    grafico = GraficoMuEpsilon(**argumentos_grafico())
    return render_template("grafico_mu_epsilon.html", **grafico.plotar_grafico())


@graficos_bp.route("/mu-epsilon/baixar-dados", methods=["GET", "POST"])
def baixar_mu_epsilon():
    grafico = GraficoMuEpsilon(**argumentos_grafico())
    return send_file(
        grafico.baixar_dados_grafico(),
        as_attachment=True,
        download_name=f"mu_epsilon_{identificador_arquivo()}.txt",
    )


# --- Perda por reflexão com espessura fixa ----------------------------------


@graficos_bp.route("/rl-espessura-fixa", methods=["GET", "POST"])
def plotar_rl_espessura_fixa():
    grafico = GraficoEspessuraFixa(
        **argumentos_grafico(), espessura_amostra=espessura_amostra_csv()
    )
    return render_template(
        "grafico_espessura_fixa.html", **grafico.plotar_grafico()
    )


@graficos_bp.route("/rl-espessura-fixa/baixar-dados", methods=["GET", "POST"])
def baixar_rl_espessura_fixa():
    espessura_amostra = espessura_amostra_csv()
    grafico = GraficoEspessuraFixa(
        **argumentos_grafico(), espessura_amostra=espessura_amostra
    )
    return send_file(
        grafico.baixar_dados_grafico(),
        as_attachment=True,
        download_name=f"{espessura_amostra}_mm.txt",
    )


# --- Perda por reflexão com espessura variável ------------------------------


@graficos_bp.route("/rl-espessura-variavel", methods=["GET", "POST"])
def plotar_rl_espessura_variavel():
    inicio, fim, passo = _ler_faixa_variavel(request.values)

    # Armazena na sessão para que a rota de baixar dados possa usar os valores
    session["inicio"] = inicio
    session["fim"] = fim
    session["passo"] = passo

    grafico = GraficoEspessuraVariavel(**argumentos_grafico())
    dados_plotagem = grafico.plotar_grafico(inicio=inicio, fim=fim, passo=passo)
    return render_template("grafico_espessura_variavel.html", **dados_plotagem)


@graficos_bp.route(
    "/rl-espessura-variavel/baixar-dados", methods=["GET", "POST"]
)
def baixar_rl_espessura_variavel():
    inicio, fim, passo = _ler_faixa_variavel(session)
    grafico = GraficoEspessuraVariavel(**argumentos_grafico())
    pasta_arquivos_saida = grafico.baixar_dados_grafico(
        inicio=inicio, fim=fim, passo=passo
    )
    caminho_zip = compactar_pasta(pasta_arquivos_saida, identificador_arquivo())
    return send_file(
        caminho_zip,
        as_attachment=True,
        download_name=f"{identificador_arquivo()}.zip",
    )


# --- Perda por reflexão com espessura dinâmica (slider) ---------------------


@graficos_bp.route("/rl-espessura-dinamica", methods=["GET", "POST"])
def plotar_rl_espessura_dinamica():
    inicio_slider = ler_numero(
        request.values, "inicio_slider", "Espessura mínima"
    )
    fim_slider = ler_numero(request.values, "fim_slider", "Espessura máxima")
    validar_faixa(
        inicio_slider, fim_slider, "Espessura mínima", "Espessura máxima"
    )
    # Na primeira exibição o slider começa na espessura mínima
    espessura_amostra = ler_numero(
        request.values, "espessura_amostra", "Espessura", padrao=inicio_slider
    )
    espessura_amostra = min(max(espessura_amostra, inicio_slider), fim_slider)

    # Chave própria: não sobrescreve a espessura lida do arquivo do VNA
    session["espessura_dinamica"] = espessura_amostra

    grafico = GraficoEspessuraDinamica(**argumentos_grafico())
    dados_plotagem = grafico.plotar_grafico(
        espessura_amostra=espessura_amostra,
        inicio_slider=inicio_slider,
        fim_slider=fim_slider,
    )
    return render_template("grafico_espessura_dinamica.html", **dados_plotagem)


@graficos_bp.route(
    "/rl-espessura-dinamica/baixar-dados", methods=["GET", "POST"]
)
def baixar_rl_espessura_dinamica():
    espessura_amostra = ler_numero(session, "espessura_dinamica", "Espessura")
    validar_espessura(espessura_amostra, "Espessura")
    grafico = GraficoEspessuraDinamica(**argumentos_grafico())
    return send_file(
        grafico.baixar_dados_grafico(espessura_amostra),
        as_attachment=True,
        download_name=f"{espessura_amostra}_mm.txt",
    )
