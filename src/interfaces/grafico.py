import io
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any

import numpy as np
from matplotlib.figure import Figure

from src.utils.caminhos import pasta_graficos_gerados

logger = logging.getLogger(__name__)

TAMANHO_FIGURA = (10, 5)


class Grafico(ABC):
    """
    Base para as classes responsáveis pela criação de gráficos a partir dos
    dados extraídos do arquivo .txt gerado com base no .csv do VNA.

    Os parâmetros específicos de cada gráfico são recebidos no construtor, de
    modo que ``plotar_grafico`` e ``baixar_dados_grafico`` têm a mesma
    assinatura em todas as subclasses.
    """

    def __init__(
        self,
        nome_arquivo_csv: str,
        caminho_arquivo_txt: str,
        unidade_frequencia: str,
        identificador_arquivo: str,
    ):
        """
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

    def _ler_dados_arquivo_txt(self) -> np.ndarray:
        """
        Extrai os dados do arquivo .txt gerado com base no arquivo .csv obtido
        com o Vector Network Analyzer (VNA).

        Returns:
            np.ndarray: Matriz com uma linha por frequência medida e as colunas
                frequência, e', e'', u' e u''.
        """
        logger.info("Lendo dados do arquivo %s.", self._caminho_arquivo_txt)
        return np.loadtxt(self._caminho_arquivo_txt, ndmin=2)

    def _rotulo_frequencia(self) -> str:
        return f"Frequência ({self._unidade_frequencia})"

    def _salvar_figura(self, fig: Figure, prefixo: str) -> dict[str, Any]:
        """
        Salva a figura em ``images/graficos_gerados`` e retorna os dados
        necessários para exibi-la no template.
        """
        nome_arquivo_imagem = f"{prefixo}_{self._identificador_arquivo}.png"
        caminho_imagem = str(pasta_graficos_gerados() / nome_arquivo_imagem)
        fig.savefig(caminho_imagem)
        logger.info("Gráfico salvo em %s.", caminho_imagem)
        return {
            "caminho_imagem": caminho_imagem,
            "nome_arquivo_imagem": nome_arquivo_imagem,
            "timestamp": datetime.now().timestamp(),  # usado para cache busting
        }

    @staticmethod
    def _figura_em_png(fig: Figure) -> bytes:
        """Renderiza a figura como PNG em memória, sem gravar arquivo."""
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png")
        return buffer.getvalue()

    @abstractmethod
    def plotar_grafico(self) -> dict[str, Any]:
        """
        Plota o gráfico referente à amostra analisada pelo usuário e obtém os
        dados necessários para renderizá-lo.

        Returns:
            dict[str, Any]: Dados necessários para renderizar o gráfico.
        """

    @abstractmethod
    def baixar_dados_grafico(self) -> str:
        """
        Gera o(s) arquivo(s) para download com os dados apresentados no gráfico.

        Returns:
            str: Caminho do arquivo (ou pasta) gerado.
        """
