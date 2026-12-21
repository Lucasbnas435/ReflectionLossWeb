import logging

from flask import Blueprint, render_template, request, send_file, session

from src.controllers.sessao import (
    argumentos_grafico,
    espessura_amostra_csv,
    identificador_arquivo,
)
from src.models.grafico_espessura_dinamica import GraficoEspessuraDinamica
from src.models.grafico_espessura_fixa import GraficoEspessuraFixa
from src.models.grafico_espessura_variavel import GraficoEspessuraVariavel
from src.models.grafico_mu_epsilon import GraficoMuEpsilon
from src.services.zip_service import compactar_pasta

logger = logging.getLogger(__name__)

graficos_bp = Blueprint("graficos", __name__, url_prefix="/grafico")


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
    inicio = float(request.form.get("inicio", 0.1))
    fim = float(request.form.get("fim", 10.0))
    passo = float(request.form.get("passo", 1.0))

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
    grafico = GraficoEspessuraVariavel(**argumentos_grafico())
    pasta_arquivos_saida = grafico.baixar_dados_grafico(
        inicio=float(session.get("inicio", 0.1)),
        fim=float(session.get("fim", 10.0)),
        passo=float(session.get("passo", 1.0)),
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
    espessura_amostra = float(request.form.get("espessura_amostra", 1.0))
    inicio_slider = float(request.form.get("inicio_slider", 0.1))
    fim_slider = float(request.form.get("fim_slider", 10.0))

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
    espessura_amostra = float(session.get("espessura_dinamica", 1.0))
    grafico = GraficoEspessuraDinamica(**argumentos_grafico())
    return send_file(
        grafico.baixar_dados_grafico(espessura_amostra),
        as_attachment=True,
        download_name=f"{espessura_amostra}_mm.txt",
    )
