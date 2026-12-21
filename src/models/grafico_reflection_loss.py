import logging
from abc import ABC, abstractmethod
from typing import Any

import numpy as np

from src.interfaces.grafico import Grafico
from src.utils.unidades import fator_frequencia_hz

logger = logging.getLogger(__name__)


class GraficoReflectionLoss(Grafico, ABC):
    def __init__(
        self,
        nome_arquivo_csv: str,
        caminho_arquivo_txt: str,
        unidade_frequencia: str,
        identificador_arquivo: str,
    ):
        """
        Construtor da classe abstrata GraficoReflectionLoss.

        Args:
            nome_arquivo_csv (str): Nome do arquivo csv que foi enviado pelo usuário.
            caminho_arquivo_txt (str): Caminho do arquivo txt que será lido.
            unidade_frequencia (str): Unidade de medida da frequência.
            identificador_arquivo (str): Identificador único dos arquivos .csv e .txt.
        """
        self._nome_arquivo_csv = nome_arquivo_csv
        self._caminho_arquivo_txt = caminho_arquivo_txt
        self._unidade_frequencia = unidade_frequencia
        self._identificador_arquivo = identificador_arquivo

    def _ler_dados_arquivo_txt(self) -> list[str]:
        """
        Extrai os dados do arquivo .txt gerado com base no arquivo .csv obtido com o Vector Network Analyzer (VNA).

        O arquivo contém os dados da medição realizada, além da Permeabilidade Magnética e
        Permissividade Elétrica por frequência, necessária para o cálculo da Perda por
        Reflexão (Reflection Loss).

        Returns:
            list[str]: Lista em que cada elemento é uma linha do arquivo txt.
        """
        logger.info(
            "Lendo dados do arquivo txt para cálculo da Perda por Reflexão (RL)."
        )
        with open(self._caminho_arquivo_txt, "r") as arquivo_txt:
            return arquivo_txt.readlines()

    def _calcular_rl(
        self, conteudo_arquivo_txt: list[str], espessura_amostra: float
    ) -> tuple[list[float], list[float]]:
        logger.info("Iniciando cálculo da Perda por Reflexão (RL).")
        # Ajuste da Referencia de L1 e L2
        # [m] Espessura da amostra (Livro chama de L)
        d = espessura_amostra * 1e-3
        fator_hz = fator_frequencia_hz(self._unidade_frequencia)

        # CONSTANTES
        C = 2.998e8  # [m/s] #velocidade da Luz no vacuo

        # Vetores - 1
        frequencias_plotagem = []  # frequencias para plotar o gráfico [GHz]

        # Vetores - 2
        er_r = []  # permissividade elétrica real
        er_i = []  # permissividade elétrica imaginaria
        ur_r = []  # permeabilidade magnética real
        ur_i = []  # permeabilidade magnética imaginaria

        permissividade_eletrica = []
        permeabilidade_magnetica = []

        # Vetores - 3
        s11_v = []  # [a.u]

        for n, linha in enumerate(conteudo_arquivo_txt):
            dados = linha.split("\t")
            # frequencia
            frequencia = float(dados[0])  # na unidade informada pelo VNA
            frequencias_plotagem.append(frequencia)
            frequencia_hz = frequencia * fator_hz

            # Permissividade NRW
            ex = float(dados[1]) + 1j * float(dados[2])
            er_r.append(ex.real)
            er_i.append(ex.imag)
            permissividade_eletrica.append(ex)

            # Permeabilidade NRW
            ux = float(dados[3]) + 1j * float(dados[4])
            ur_r.append(ux.real)
            ur_i.append(ux.imag)
            permeabilidade_magnetica.append(ux)

            # *********************Calculo da Refletividade (RL)***************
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
            # Calcular impedância de entrada
            z = (
                50
                * (permeabilidade_magnetica[n] / permissividade_eletrica[n])
                ** (1.0 / 2.0)
            ) * np.tanh(
                1j
                * (2 * np.pi * d * frequencia_hz / C)
                * (
                    (permeabilidade_magnetica[n] * permissividade_eletrica[n])
                    ** (1.0 / 2.0)
                )
            )
            db = -20 * np.log10(
                abs((z - 50) / (z + 50))
            )  # [dB] somente para voltagem
            s11_v.append(round(db, 5))

        logger.info("Cálculo da Perda por Reflexão (RL) finalizado.")
        return frequencias_plotagem, s11_v

    @abstractmethod
    def plotar_grafico(self) -> dict[str, Any]:
        """Método documentado na interface Grafico."""

    @abstractmethod
    def baixar_dados_grafico(self) -> str:
        """Método documentado na interface Grafico."""
