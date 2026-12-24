"""
Rotas dos gráficos.

Cada gráfico tem três rotas: a página, a imagem (PNG gerado em memória e
servido sem cache) e o download dos dados (também gerado em memória). Nada é
gravado em disco.
"""

import io

from flask import (
    Blueprint,
    Response,
    render_template,
    request,
    send_file,
    url_for,
)

from src.controllers.sessao import (
    argumentos_grafico,
    arquivo_enviado_disponivel,
    espessura_amostra_csv,
    redirecionar_para_envio,
)
from src.exceptions import ParametroInvalidoError
from src.models.grafico import ArquivoDownload, Grafico
from src.models.grafico_espessura_dinamica import GraficoEspessuraDinamica
from src.models.grafico_espessura_fixa import GraficoEspessuraFixa
from src.models.grafico_espessura_variavel import GraficoEspessuraVariavel
from src.models.grafico_mu_epsilon import GraficoMuEpsilon
from src.utils.validacao import (
    ESPESSURA_MAXIMA_MM,
    ler_numero,
    validar_espessura,
    validar_faixa,
    validar_faixa_variavel,
)

graficos_bp = Blueprint("graficos", __name__, url_prefix="/grafico")


@graficos_bp.before_request
def exigir_arquivo_enviado():
    """Todas as rotas de gráfico dependem de um arquivo já enviado."""
    if not arquivo_enviado_disponivel():
        return redirecionar_para_envio()
    return None


def _resposta_png(grafico: Grafico) -> Response:
    resposta = Response(grafico.gerar_png(), mimetype="image/png")
    # A mesma URL mostra gráficos diferentes conforme o arquivo da sessão
    resposta.headers["Cache-Control"] = "no-store"
    return resposta


def _resposta_download(arquivo: ArquivoDownload) -> Response:
    return send_file(
        io.BytesIO(arquivo.conteudo),
        mimetype=arquivo.mimetype,
        as_attachment=True,
        download_name=arquivo.nome,
    )


def _erro_imagem(erro: ParametroInvalidoError) -> Response:
    """Erro para o <img>: volta como texto (status 400), sem redirecionar."""
    return Response(str(erro), status=400, mimetype="text/plain")


# --- Permeabilidade (mu) e permissividade (epsilon) -------------------------


def _grafico_mu_epsilon() -> GraficoMuEpsilon:
    return GraficoMuEpsilon(**argumentos_grafico())


@graficos_bp.route("/mu-epsilon")
def plotar_mu_epsilon():
    return render_template(
        "grafico_mu_epsilon.html",
        url_imagem=url_for("graficos.imagem_mu_epsilon"),
    )


@graficos_bp.route("/mu-epsilon/imagem")
def imagem_mu_epsilon():
    return _resposta_png(_grafico_mu_epsilon())


@graficos_bp.route("/mu-epsilon/baixar-dados")
def baixar_mu_epsilon():
    return _resposta_download(_grafico_mu_epsilon().gerar_download())


# --- Perda por reflexão com espessura fixa ----------------------------------


def _grafico_espessura_fixa() -> GraficoEspessuraFixa:
    """Gráfico com a espessura do arquivo (recusada se fora dos limites)."""
    espessura_amostra = espessura_amostra_csv()
    validar_espessura(espessura_amostra, "Espessura informada no arquivo")
    return GraficoEspessuraFixa(
        **argumentos_grafico(), espessura_amostra=espessura_amostra
    )


@graficos_bp.route("/rl-espessura-fixa")
def plotar_rl_espessura_fixa():
    _grafico_espessura_fixa()  # valida a espessura antes de montar a página
    return render_template(
        "grafico_espessura_fixa.html",
        url_imagem=url_for("graficos.imagem_rl_espessura_fixa"),
        espessura_amostra=espessura_amostra_csv(),
    )


@graficos_bp.route("/rl-espessura-fixa/imagem")
def imagem_rl_espessura_fixa():
    try:
        grafico = _grafico_espessura_fixa()
    except ParametroInvalidoError as erro:
        return _erro_imagem(erro)
    return _resposta_png(grafico)


@graficos_bp.route("/rl-espessura-fixa/baixar-dados")
def baixar_rl_espessura_fixa():
    return _resposta_download(_grafico_espessura_fixa().gerar_download())


# --- Perda por reflexão com espessura variável ------------------------------


def _ler_faixa_variavel(origem) -> dict[str, float]:
    inicio = ler_numero(origem, "inicio", "Espessura inicial")
    fim = ler_numero(origem, "fim", "Espessura final")
    passo = ler_numero(origem, "passo", "Variação")
    validar_faixa_variavel(inicio, fim, passo)
    return {"inicio": inicio, "fim": fim, "passo": passo}


def _grafico_espessura_variavel(faixa: dict) -> GraficoEspessuraVariavel:
    return GraficoEspessuraVariavel(**argumentos_grafico(), **faixa)


@graficos_bp.route("/rl-espessura-variavel")
def plotar_rl_espessura_variavel():
    faixa = _ler_faixa_variavel(request.args)
    grafico = _grafico_espessura_variavel(faixa)
    return render_template(
        "grafico_espessura_variavel.html",
        url_imagem=url_for("graficos.imagem_rl_espessura_variavel", **faixa),
        espessura_menor_rl=grafico.espessura_menor_rl(),
        **faixa,
    )


@graficos_bp.route("/rl-espessura-variavel/imagem")
def imagem_rl_espessura_variavel():
    try:
        faixa = _ler_faixa_variavel(request.args)
    except ParametroInvalidoError as erro:
        return _erro_imagem(erro)
    return _resposta_png(_grafico_espessura_variavel(faixa))


@graficos_bp.route("/rl-espessura-variavel/baixar-dados")
def baixar_rl_espessura_variavel():
    faixa = _ler_faixa_variavel(request.args)
    return _resposta_download(
        _grafico_espessura_variavel(faixa).gerar_download()
    )


# --- Perda por reflexão com espessura dinâmica (slider) ---------------------


def _grafico_espessura_dinamica(origem) -> GraficoEspessuraDinamica:
    """Lê e valida a faixa do slider e a espessura escolhida."""
    inicio_slider = ler_numero(origem, "inicio_slider", "Espessura mínima")
    fim_slider = ler_numero(origem, "fim_slider", "Espessura máxima")
    validar_faixa(
        inicio_slider, fim_slider, "Espessura mínima", "Espessura máxima"
    )
    # Na primeira exibição o slider começa na espessura mínima
    espessura_amostra = ler_numero(
        origem, "espessura_amostra", "Espessura", padrao=inicio_slider
    )
    espessura_amostra = min(max(espessura_amostra, inicio_slider), fim_slider)
    return GraficoEspessuraDinamica(
        **argumentos_grafico(),
        espessura_amostra=espessura_amostra,
        inicio_slider=inicio_slider,
        fim_slider=fim_slider,
    )


@graficos_bp.route("/rl-espessura-dinamica")
def plotar_rl_espessura_dinamica():
    parametros = _grafico_espessura_dinamica(request.args).parametros_slider()
    return render_template(
        "grafico_espessura_dinamica.html",
        url_imagem=url_for(
            "graficos.imagem_rl_espessura_dinamica", **parametros
        ),
        espessura_maxima=f"{ESPESSURA_MAXIMA_MM:g}",
        **parametros,
    )


@graficos_bp.route("/rl-espessura-dinamica/imagem")
def imagem_rl_espessura_dinamica():
    """
    Também é chamada pelo JavaScript da página quando o slider é movido, para
    trocar a imagem sem recarregar.
    """
    try:
        grafico = _grafico_espessura_dinamica(request.args)
    except ParametroInvalidoError as erro:
        return _erro_imagem(erro)
    return _resposta_png(grafico)


@graficos_bp.route("/rl-espessura-dinamica/baixar-dados")
def baixar_rl_espessura_dinamica():
    espessura_amostra = ler_numero(
        request.args, "espessura_amostra", "Espessura"
    )
    validar_espessura(espessura_amostra, "Espessura")
    grafico = GraficoEspessuraDinamica(
        **argumentos_grafico(), espessura_amostra=espessura_amostra
    )
    return _resposta_download(grafico.gerar_download())
