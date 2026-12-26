"""
Rotas dos gráficos.

Cada gráfico tem três rotas: a página, a imagem (PNG gerado em memória e
servido sem cache) e o download dos dados (também gerado em memória). Nada é
gravado em disco.
"""

import io
from collections.abc import Mapping
from typing import Any, TypedDict

from flask import (
    Blueprint,
    Response,
    render_template,
    request,
    send_file,
    url_for,
)
from flask.typing import ResponseReturnValue
from flask_babel import gettext as _

from src.controllers.sessao import (
    argumentos_grafico,
    arquivo_enviado_disponivel,
    espessura_amostra_csv,
    redirecionar_para_envio,
)
from src.exceptions import ParametroInvalidoError
from src.models.grafico import ESCALAS_IMAGEM, ArquivoDownload, Grafico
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


class FaixaVariavel(TypedDict):
    """Parâmetros do gráfico de espessura variável, em mm."""

    inicio: float
    fim: float
    passo: float


@graficos_bp.before_request
def exigir_arquivo_enviado() -> ResponseReturnValue | None:
    """Todas as rotas de gráfico dependem de um arquivo já enviado."""
    if not arquivo_enviado_disponivel():
        return redirecionar_para_envio()
    return None


def _ler_escala(origem: Mapping[str, Any]) -> float:
    """Escala pedida em ``?escala=``; valores desconhecidos viram 1."""
    try:
        escala = float(origem.get("escala", 1))
    except (TypeError, ValueError):
        return 1.0
    return escala if escala in ESCALAS_IMAGEM else 1.0


def _urls_imagem(endpoint: str, **parametros: Any) -> dict[str, str]:
    """
    URL da imagem e o ``srcset`` com as versões 1x e 1.5x, para o
    navegador escolher a resolução adequada à densidade da tela.
    """
    srcset = ", ".join(
        f"{url_for(endpoint, **parametros, escala=f'{escala:g}')} {escala:g}x"
        for escala in ESCALAS_IMAGEM
    )
    return {
        "url_imagem": url_for(endpoint, **parametros),
        "srcset_imagem": srcset,
        "escalas_imagem": ",".join(f"{escala:g}" for escala in ESCALAS_IMAGEM),
    }


def _resposta_png(grafico: Grafico) -> Response:
    """Resposta com o PNG do gráfico na escala pedida, sem cache."""
    resposta = Response(
        grafico.gerar_png(_ler_escala(request.args)), mimetype="image/png"
    )
    # A mesma URL mostra gráficos diferentes conforme o arquivo da sessão
    resposta.headers["Cache-Control"] = "no-store"
    return resposta


def _resposta_download(arquivo: ArquivoDownload) -> Response:
    """Resposta que faz o navegador baixar o arquivo gerado em memória."""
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
    """Gráfico de mu e epsilon do arquivo da sessão."""
    return GraficoMuEpsilon(**argumentos_grafico())


@graficos_bp.route("/mu-epsilon")
def plotar_mu_epsilon() -> ResponseReturnValue:
    """Página do gráfico de mu e epsilon."""
    return render_template(
        "grafico_mu_epsilon.html",
        **_urls_imagem("graficos.imagem_mu_epsilon"),
    )


@graficos_bp.route("/mu-epsilon/imagem")
def imagem_mu_epsilon() -> ResponseReturnValue:
    """PNG do gráfico de mu e epsilon."""
    return _resposta_png(_grafico_mu_epsilon())


@graficos_bp.route("/mu-epsilon/baixar-dados")
def baixar_mu_epsilon() -> ResponseReturnValue:
    """Download dos valores de mu e epsilon medidos pelo VNA."""
    return _resposta_download(_grafico_mu_epsilon().gerar_download())


# --- Perda por reflexão com espessura fixa ----------------------------------


def _grafico_espessura_fixa() -> GraficoEspessuraFixa:
    """Gráfico com a espessura do arquivo (recusada se fora dos limites)."""
    espessura_amostra = espessura_amostra_csv()
    validar_espessura(espessura_amostra, _("Espessura informada no arquivo"))
    return GraficoEspessuraFixa(
        **argumentos_grafico(), espessura_amostra=espessura_amostra
    )


@graficos_bp.route("/rl-espessura-fixa")
def plotar_rl_espessura_fixa() -> ResponseReturnValue:
    """Página do gráfico de RL com a espessura informada no arquivo."""
    _grafico_espessura_fixa()  # valida a espessura antes de montar a página
    return render_template(
        "grafico_espessura_fixa.html",
        **_urls_imagem("graficos.imagem_rl_espessura_fixa"),
        espessura_amostra=espessura_amostra_csv(),
    )


@graficos_bp.route("/rl-espessura-fixa/imagem")
def imagem_rl_espessura_fixa() -> ResponseReturnValue:
    """PNG do gráfico de RL com espessura fixa."""
    try:
        grafico = _grafico_espessura_fixa()
    except ParametroInvalidoError as erro:
        return _erro_imagem(erro)
    return _resposta_png(grafico)


@graficos_bp.route("/rl-espessura-fixa/baixar-dados")
def baixar_rl_espessura_fixa() -> ResponseReturnValue:
    """Download da curva de RL com espessura fixa."""
    return _resposta_download(_grafico_espessura_fixa().gerar_download())


# --- Perda por reflexão com espessura variável ------------------------------


def _ler_faixa_variavel(origem: Mapping[str, Any]) -> FaixaVariavel:
    """Lê e valida a espessura inicial, a final e a variação."""
    inicio = ler_numero(origem, "inicio", _("Espessura inicial"))
    fim = ler_numero(origem, "fim", _("Espessura final"))
    passo = ler_numero(origem, "passo", _("Variação"))
    validar_faixa_variavel(inicio, fim, passo)
    return {"inicio": inicio, "fim": fim, "passo": passo}


def _grafico_espessura_variavel(
    faixa: FaixaVariavel,
) -> GraficoEspessuraVariavel:
    """Gráfico de espessura variável do arquivo da sessão."""
    return GraficoEspessuraVariavel(**argumentos_grafico(), **faixa)


@graficos_bp.route("/rl-espessura-variavel")
def plotar_rl_espessura_variavel() -> ResponseReturnValue:
    """Página do gráfico de RL para uma faixa de espessuras."""
    faixa = _ler_faixa_variavel(request.args)
    grafico = _grafico_espessura_variavel(faixa)
    parametros: dict[str, Any] = dict(faixa)
    return render_template(
        "grafico_espessura_variavel.html",
        **_urls_imagem("graficos.imagem_rl_espessura_variavel", **parametros),
        espessura_menor_rl=grafico.espessura_menor_rl(),
        **parametros,
    )


@graficos_bp.route("/rl-espessura-variavel/imagem")
def imagem_rl_espessura_variavel() -> ResponseReturnValue:
    """PNG do gráfico de RL para uma faixa de espessuras."""
    try:
        faixa = _ler_faixa_variavel(request.args)
    except ParametroInvalidoError as erro:
        return _erro_imagem(erro)
    return _resposta_png(_grafico_espessura_variavel(faixa))


@graficos_bp.route("/rl-espessura-variavel/baixar-dados")
def baixar_rl_espessura_variavel() -> ResponseReturnValue:
    """Download do zip com as curvas de RL da faixa de espessuras."""
    faixa = _ler_faixa_variavel(request.args)
    return _resposta_download(
        _grafico_espessura_variavel(faixa).gerar_download()
    )


# --- Perda por reflexão com espessura dinâmica (slider) ---------------------


def _grafico_espessura_dinamica(
    origem: Mapping[str, Any],
) -> GraficoEspessuraDinamica:
    """Lê e valida a faixa do slider e a espessura escolhida."""
    rotulo_minima, rotulo_maxima = _("Espessura mínima"), _("Espessura máxima")
    inicio_slider = ler_numero(origem, "inicio_slider", rotulo_minima)
    fim_slider = ler_numero(origem, "fim_slider", rotulo_maxima)
    validar_faixa(inicio_slider, fim_slider, rotulo_minima, rotulo_maxima)
    # Na primeira exibição o slider começa na espessura mínima
    espessura_amostra = ler_numero(
        origem, "espessura_amostra", _("Espessura"), padrao=inicio_slider
    )
    espessura_amostra = min(max(espessura_amostra, inicio_slider), fim_slider)
    return GraficoEspessuraDinamica(
        **argumentos_grafico(),
        espessura_amostra=espessura_amostra,
        inicio_slider=inicio_slider,
        fim_slider=fim_slider,
    )


@graficos_bp.route("/rl-espessura-dinamica")
def plotar_rl_espessura_dinamica() -> ResponseReturnValue:
    """Página do gráfico de RL com a espessura escolhida em um slider."""
    parametros: dict[str, Any] = dict(
        _grafico_espessura_dinamica(request.args).parametros_slider()
    )
    return render_template(
        "grafico_espessura_dinamica.html",
        **_urls_imagem("graficos.imagem_rl_espessura_dinamica", **parametros),
        espessura_maxima=f"{ESPESSURA_MAXIMA_MM:g}",
        **parametros,
    )


@graficos_bp.route("/rl-espessura-dinamica/imagem")
def imagem_rl_espessura_dinamica() -> ResponseReturnValue:
    """
    PNG do gráfico dinâmico. Também é chamada pelo JavaScript da página
    quando o slider é movido, para trocar a imagem sem recarregar.
    """
    try:
        grafico = _grafico_espessura_dinamica(request.args)
    except ParametroInvalidoError as erro:
        return _erro_imagem(erro)
    return _resposta_png(grafico)


@graficos_bp.route("/rl-espessura-dinamica/baixar-dados")
def baixar_rl_espessura_dinamica() -> ResponseReturnValue:
    """Download da curva de RL para a espessura escolhida no slider."""
    espessura_amostra = ler_numero(
        request.args, "espessura_amostra", _("Espessura")
    )
    validar_espessura(espessura_amostra, _("Espessura"))
    grafico = GraficoEspessuraDinamica(
        **argumentos_grafico(), espessura_amostra=espessura_amostra
    )
    return _resposta_download(grafico.gerar_download())
