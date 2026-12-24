import logging
import math
from abc import ABC
from typing import Any

import numpy as np
from matplotlib import colormaps
from matplotlib.figure import Figure

from src.interfaces.grafico import TAMANHO_FIGURA, Grafico
from src.utils.caminhos import pasta_saidas
from src.utils.unidades import fator_frequencia_hz

logger = logging.getLogger(__name__)

C = 2.998e8  # [m/s] velocidade da luz no vácuo
Z0 = 50  # [ohm] impedância de referência (cancela-se no cálculo da RL)
MAXIMO_CURVAS_LEGENDA_INTERNA = 10


class GraficoReflectionLoss(Grafico, ABC):
    """Base dos gráficos de Perda por Reflexão (Reflection Loss)."""

    def _calcular_rl(
        self, dados: np.ndarray, espessura_amostra: float
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Calcula a Perda por Reflexão para uma espessura de amostra.

        Args:
            dados (np.ndarray): Matriz lida por ``_ler_dados_arquivo_txt``.
            espessura_amostra (float): Espessura da amostra em mm.

        Returns:
            tuple[np.ndarray, np.ndarray]: Frequências (na unidade do VNA) e
                RL (dB) correspondentes.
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
        self, dados: np.ndarray, espessuras: list[float]
    ) -> tuple[Figure, float]:
        """
        Cria a figura com uma curva de RL por espessura.

        Returns:
            tuple[Figure, float]: A figura e a espessura cuja curva atinge a
                menor RL.
        """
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

        menor_rl_global = float("inf")
        espessura_menor_rl = float("inf")
        for espessura, cor in zip(espessuras, cores):
            frequencias, rl = self._calcular_rl(dados, espessura)
            if rl.min() < menor_rl_global:
                menor_rl_global = rl.min()
                espessura_menor_rl = espessura
            ax.plot(frequencias, rl, label=str(espessura), color=cor)

        if muitas_curvas:
            # Legenda em colunas fora da área do gráfico, para não ser cortada
            ax.legend(
                title="Espessura (mm)",
                loc="upper left",
                bbox_to_anchor=(1.01, 1),
                ncol=math.ceil(len(espessuras) / 17),
                fontsize="small",
            )
        else:
            ax.legend(title="Espessura (mm)")
        ax.set_xlabel(self._rotulo_frequencia())
        ax.set_ylabel("Perda por Reflexão (dB)")
        ax.set_title(f"Arquivo: {self._nome_arquivo_csv}")
        return fig, espessura_menor_rl

    def _plotar_curvas(
        self, dados: np.ndarray, espessuras: list[float], prefixo: str
    ) -> tuple[dict[str, Any], float]:
        """
        Plota uma curva de RL por espessura no mesmo gráfico e salva a imagem.

        Returns:
            tuple[dict[str, Any], float]: Dados da imagem salva e a espessura
                cuja curva atinge a menor RL.
        """
        fig, espessura_menor_rl = self._criar_figura_curvas(dados, espessuras)
        return self._salvar_figura(fig, prefixo), espessura_menor_rl

    def _gravar_curva(
        self,
        caminho_arquivo: str,
        frequencias: np.ndarray,
        rl: np.ndarray,
    ) -> None:
        """Grava os dados de uma curva de RL em um arquivo .txt."""
        with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
            # Cabeçalho do arquivo enviado para download
            arquivo.write(f"Frequência({self._unidade_frequencia})\tRL(dB)")
            for frequencia, valor_rl in zip(frequencias, rl):
                arquivo.write(f"\n{frequencia:.6f}\t{valor_rl:.6f}")

    def _plotar_espessura_unica(
        self, espessura_amostra: float, prefixo: str
    ) -> dict[str, Any]:
        """Plota a curva de RL de uma única espessura."""
        dados_imagem, _ = self._plotar_curvas(
            self._ler_dados_arquivo_txt(), [espessura_amostra], prefixo
        )
        return dados_imagem

    def _baixar_espessura_unica(self, espessura_amostra: float) -> str:
        """Gera o .txt com a curva de RL de uma única espessura."""
        caminho_arquivo = str(
            pasta_saidas(self._identificador_arquivo)
            / f"mm_{round(espessura_amostra, 2)}mm.txt"
        )
        frequencias, rl = self._calcular_rl(
            self._ler_dados_arquivo_txt(), espessura_amostra
        )
        self._gravar_curva(caminho_arquivo, frequencias, rl)
        logger.info("Arquivo de dados gerado em %s.", caminho_arquivo)
        return caminho_arquivo
