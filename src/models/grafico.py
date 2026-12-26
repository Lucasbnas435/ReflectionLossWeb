"""
Classe base dos gráficos gerados a partir do arquivo de dados do VNA.

Cada gráfico gera, em memória, a imagem PNG (``gerar_png``) e o arquivo com
os dados para download (``gerar_download``).
"""

import io
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt
from flask_babel import gettext as _
from matplotlib.figure import Figure
from werkzeug.utils import secure_filename

logger = logging.getLogger(__name__)

TAMANHO_FIGURA = (10, 5)  # polegadas; a 100 dpi, 1000 x 500 pixels
DPI_BASE = 100
# Escalas da imagem para telas de alta densidade (ex.: Windows em 150%).
# Limitada a 1,5x: uma versão 2x quase dobraria o tempo de geração no servidor
ESCALAS_IMAGEM = (1.0, 1.5)
# Linha fina: os dados medidos têm ruído e 1601 pontos por curva
ESPESSURA_LINHA = 1.0


@dataclass(frozen=True)
class ArquivoDownload:
    """Arquivo gerado em memória para ser enviado ao usuário."""

    conteudo: bytes
    nome: str
    mimetype: str = "text/plain"


class Grafico(ABC):
    """
    Base para as classes responsáveis pela criação de gráficos a partir dos
    dados extraídos do arquivo .txt gerado com base no .csv do VNA.

    Os parâmetros específicos de cada gráfico são recebidos no construtor, de
    modo que ``gerar_png`` e ``gerar_download`` têm a mesma assinatura em
    todas as subclasses. Nada é gravado em disco: imagens e downloads são
    gerados em memória.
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
            nome_arquivo_csv: Nome do arquivo csv enviado pelo usuário.
            caminho_arquivo_txt: Caminho do arquivo txt que será lido.
            unidade_frequencia: Unidade de medida da frequência.
            identificador_arquivo: Identificador único do envio.
        """
        self._nome_arquivo_csv = nome_arquivo_csv
        self._caminho_arquivo_txt = caminho_arquivo_txt
        self._unidade_frequencia = unidade_frequencia
        self._identificador_arquivo = identificador_arquivo

    def _ler_dados_arquivo_txt(self) -> npt.NDArray[np.float64]:
        """
        Extrai os dados do arquivo .txt gerado com base no arquivo .csv obtido
        com o Vector Network Analyzer (VNA).

        Returns:
            np.ndarray: Matriz com uma linha por frequência medida e as colunas
                frequência, e', e'', u' e u''.
        """
        logger.info("Lendo dados do arquivo %s.", self._caminho_arquivo_txt)
        return np.loadtxt(self._caminho_arquivo_txt, ndmin=2)

    def _prefixo_download(self) -> str:
        """
        Prefixo dos arquivos baixados, a partir do nome do CSV enviado
        (ex.: "Amostra 1.csv" -> "Amostra_1"), para o usuário reconhecê-los.
        """
        nome = Path(self._nome_arquivo_csv).name
        if nome.lower().endswith(".csv"):
            nome = nome[: -len(".csv")]
        return secure_filename(nome) or "amostra"

    def _titulo_arquivo(self) -> str:
        """Título dos gráficos, com o nome do arquivo enviado."""
        return _("Arquivo: %(nome)s", nome=self._nome_arquivo_csv)

    def _rotulo_frequencia(self) -> str:
        """Rótulo do eixo x, com a unidade de frequência do arquivo."""
        return _("Frequência (%(unidade)s)", unidade=self._unidade_frequencia)

    @staticmethod
    def _figura_em_png(fig: Figure, escala: float = 1.0) -> bytes:
        """
        Renderiza a figura como PNG em memória, sem gravar arquivo, com
        ``escala`` vezes a resolução base (1000 x 500 pixels).
        """
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=DPI_BASE * escala)
        return buffer.getvalue()

    @abstractmethod
    def gerar_png(self, escala: float = 1.0) -> bytes:
        """
        Gera a imagem PNG do gráfico referente à amostra analisada.

        Args:
            escala: Multiplicador da resolução (1.5 para telas de alta
                densidade), um dos valores de ``ESCALAS_IMAGEM``.

        Returns:
            bytes: Conteúdo do PNG, gerado em memória.
        """

    @abstractmethod
    def gerar_download(self) -> ArquivoDownload:
        """
        Gera o arquivo para download com os dados apresentados no gráfico.

        Returns:
            ArquivoDownload: Conteúdo, nome e tipo do arquivo, em memória.
        """
