"""
Cálculo da Perda por Reflexão (RL) e código comum aos gráficos de RL.

A RL segue o modelo de linha de transmissão para uma camada única de
material sobre uma placa metálica; veja ``GraficoReflectionLoss._calcular_rl``
para a equação e a convenção de sinais.
"""

import math
from abc import ABC

import numpy as np
import numpy.typing as npt
from flask_babel import gettext as _
from matplotlib import colormaps
from matplotlib.figure import Figure

from src.models.grafico import (
    ESPESSURA_LINHA,
    TAMANHO_FIGURA,
    ArquivoDownload,
    Grafico,
)
from src.utils.unidades import fator_frequencia_hz

C = 2.998e8  # [m/s] velocidade da luz no vácuo
Z0 = 50  # [ohm] impedância de referência (cancela-se no cálculo da RL)
MAXIMO_CURVAS_LEGENDA_INTERNA = 10

Matriz = npt.NDArray[np.float64]


class GraficoReflectionLoss(Grafico, ABC):
    """Base dos gráficos de Perda por Reflexão (Reflection Loss)."""

    def _calcular_rl(
        self, dados: Matriz, espessura_amostra: float
    ) -> tuple[Matriz, Matriz]:
        """
        Calcula a Perda por Reflexão para uma espessura de amostra.

        Args:
            dados: Matriz lida por ``_ler_dados_arquivo_txt``.
            espessura_amostra: Espessura da amostra em mm.

        Returns:
            Frequências (na unidade do VNA) e RL (dB) correspondentes.
        """
        frequencias = dados[:, 0]  # na unidade informada pelo VNA
        frequencias_hz = frequencias * fator_frequencia_hz(
            self._unidade_frequencia
        )

        # [m] Espessura da amostra (Livro chama de L)
        d = espessura_amostra * 1e-3

        # Permissividade e permeabilidade relativas (NRW)
        permissividade_eletrica = dados[:, 1] + 1j * dados[:, 2]
        permeabilidade_magnetica = dados[:, 3] + 1j * dados[:, 4]

        # Modelo de camada única sobre placa metálica (curto-circuito):
        #   Zin = Z0 * sqrt(mu/eps) * tanh(j * 2*pi*f*d/c * sqrt(mu*eps))
        #   RL  = -20 * log10(|(Zin - Z0) / (Zin + Z0)|)
        #
        # Convenção de sinais (mantida intencionalmente): eps = e' + j*e''
        # e mu = u' + j*u'', com e'' e u'' positivos como exportados pelo
        # VNA. Com essa convenção, |(Zin - Z0)/(Zin + Z0)| é exatamente o
        # inverso de |Gamma| calculado na convenção física
        # eps = e' - j*e'' (que usa o complexo conjugado). Assim,
        # -20*log10(...) = 20*log10(|Gamma|): a RL sai em dB negativos e
        # o mínimo da curva indica a maior absorção.
        z = (
            Z0 * (permeabilidade_magnetica / permissividade_eletrica) ** 0.5
        ) * np.tanh(
            1j
            * (2 * np.pi * d * frequencias_hz / C)
            * ((permeabilidade_magnetica * permissividade_eletrica) ** 0.5)
        )
        rl = -20 * np.log10(np.abs((z - Z0) / (z + Z0)))  # [dB]
        return frequencias, rl

    def _criar_figura_curvas(
        self, dados: Matriz, espessuras: list[float]
    ) -> Figure:
        """Cria a figura com uma curva de RL por espessura."""
        muitas_curvas = len(espessuras) > MAXIMO_CURVAS_LEGENDA_INTERNA
        fig = Figure(
            figsize=TAMANHO_FIGURA,
            layout="constrained" if muitas_curvas else None,
        )
        ax = fig.subplots()

        # Até 10 curvas, cores padrão do Matplotlib; acima disso as cores se
        # repetiriam, então usa um degradê (da menor para a maior espessura)
        cores = (
            colormaps["viridis"](np.linspace(0, 0.95, len(espessuras)))
            if muitas_curvas
            else [None] * len(espessuras)
        )

        for espessura, cor in zip(espessuras, cores, strict=True):
            frequencias, rl = self._calcular_rl(dados, espessura)
            ax.plot(
                frequencias,
                rl,
                label=str(espessura),
                color=cor,
                linewidth=ESPESSURA_LINHA,
            )

        if muitas_curvas:
            # Legenda em colunas fora da área do gráfico, para não ser cortada
            ax.legend(
                title=_("Espessura (mm)"),
                loc="upper left",
                bbox_to_anchor=(1.01, 1),
                ncol=math.ceil(len(espessuras) / 17),
                fontsize="small",
            )
        else:
            ax.legend(title=_("Espessura (mm)"))
        ax.set_xlabel(self._rotulo_frequencia())
        ax.set_ylabel(_("Perda por Reflexão (dB)"))
        ax.set_title(self._titulo_arquivo())
        return fig

    def _texto_curva(self, frequencias: Matriz, rl: Matriz) -> str:
        """Conteúdo do .txt de download com uma curva de RL."""
        linhas = [f"Frequência({self._unidade_frequencia})\tRL(dB)"]
        linhas += [
            f"{frequencia:.6f}\t{valor_rl:.6f}"
            for frequencia, valor_rl in zip(frequencias, rl, strict=True)
        ]
        return "\n".join(linhas)

    def _png_espessura_unica(
        self, espessura_amostra: float, escala: float
    ) -> bytes:
        """PNG com a curva de RL de uma única espessura."""
        fig = self._criar_figura_curvas(
            self._ler_dados_arquivo_txt(), [espessura_amostra]
        )
        return self._figura_em_png(fig, escala)

    def _download_espessura_unica(
        self, espessura_amostra: float
    ) -> ArquivoDownload:
        """Arquivo .txt com a curva de RL de uma única espessura."""
        frequencias, rl = self._calcular_rl(
            self._ler_dados_arquivo_txt(), espessura_amostra
        )
        return ArquivoDownload(
            conteudo=self._texto_curva(frequencias, rl).encode("utf-8"),
            nome=f"{self._prefixo_download()}_rl_{espessura_amostra:g}mm.txt",
        )
