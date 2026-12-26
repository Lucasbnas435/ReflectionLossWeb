"""
Leitura e validação do arquivo .csv exportado pelo VNA (Vector Network
Analyzer).

O software do VNA gera sempre a mesma estrutura: 15 linhas de cabeçalho
(com os metadados da medição em colunas fixas), 1601 pontos de medição com
as colunas ``frequency, e', e'', u', u''`` e uma linha em branco no final.
``DadosVna.processar`` valida essa estrutura, extrai os metadados e grava o
arquivo .txt (colunas separadas por TAB) usado pelos gráficos.
"""

import csv
import logging
from dataclasses import dataclass

from flask_babel import gettext as _

from src.exceptions import ArquivoVnaInvalidoError
from src.utils.caminhos import caminho_csv_enviado, caminho_txt_gerado
from src.utils.unidades import FATORES_FREQUENCIA_HZ

logger = logging.getLogger(__name__)

# Estrutura fixa do arquivo exportado pelo VNA
LINHAS_CABECALHO = 15  # linhas antes do primeiro ponto medido
INDICE_LINHA_COLUNAS = 14  # "frequency(GHz),e',e'',u',u''"
INDICE_ULTIMO_PONTO = 1615  # 1601 pontos medidos (linhas 15 a 1615)
COLUNAS_POR_PONTO = 5

# Bandas de frequência reconhecidas: (código, início em GHz, fim em GHz)
BANDAS_GHZ = (
    ("X", 8.0, 12.4),
    ("Ku", 12.4, 18.0),
    ("K", 18.0, 26.0),
    ("Ka", 26.0, 40.0),
)


@dataclass(frozen=True)
class MetadadosVna:
    """Informações da medição lidas do cabeçalho e dos dados do arquivo."""

    frequencia_corte: float
    unidade_frequencia: str
    comprimento_suporte_amostra: float  # offset do porta-amostra, em mm
    distancia_amostra: float  # mm
    espessura_amostra: float  # mm
    ifbw: float  # Hz
    power: float  # dBm
    frequencia_inicial: float  # na unidade do arquivo
    frequencia_final: float  # na unidade do arquivo

    @property
    def banda(self) -> str | None:
        """
        Código da banda que contém toda a faixa medida ("X", "Ku", "K" ou
        "Ka"), ou ``None`` se não for reconhecida. O nome exibido é traduzido
        na página, no idioma escolhido.
        """
        fator_ghz = FATORES_FREQUENCIA_HZ[self.unidade_frequencia] / 1e9
        inicial_ghz = self.frequencia_inicial * fator_ghz
        final_ghz = self.frequencia_final * fator_ghz
        for codigo, inicio, fim in BANDAS_GHZ:
            if inicial_ghz >= inicio and final_ghz <= fim:
                return codigo
        return None


def _linha_de_dados_valida(colunas: list[str]) -> bool:
    """Indica se a linha tem exatamente os 5 valores numéricos esperados."""
    if len(colunas) != COLUNAS_POR_PONTO:
        return False
    try:
        for valor in colunas:
            float(valor)
    except ValueError:
        return False
    return True


class DadosVna:
    """
    Arquivo do VNA enviado pelo usuário, identificado por um UUID.

    O CSV é lido de ``caminho_arquivo_csv`` e o resultado é gravado em
    ``caminho_arquivo_txt`` (ambos na pasta de dados).
    """

    def __init__(self, identificador_arquivo: str):
        """
        Args:
            identificador_arquivo (str): Identificador único do envio.
        """
        self.identificador_arquivo = identificador_arquivo
        self.caminho_arquivo_csv = str(
            caminho_csv_enviado(identificador_arquivo)
        )
        self.caminho_arquivo_txt = str(
            caminho_txt_gerado(identificador_arquivo)
        )

    def processar(self) -> MetadadosVna:
        """
        Lê o CSV uma única vez, valida a estrutura, grava o .txt de dados e
        devolve os metadados da medição.

        Raises:
            ArquivoVnaInvalidoError: Se o arquivo não seguir o formato do VNA.
                Nesse caso o .txt não é gravado.
        """
        logger.info("Processando arquivo csv %s.", self.caminho_arquivo_csv)
        linhas = self._ler_linhas()
        metadados = self._extrair_metadados(linhas)
        linhas_dados = self._extrair_linhas_dados(linhas)
        self._gravar_txt(linhas_dados)
        logger.info("Arquivo txt gerado em %s.", self.caminho_arquivo_txt)
        return metadados

    def _ler_linhas(self) -> list[str]:
        """Linhas do CSV, validando a quantidade e o cabeçalho de colunas."""
        try:
            with open(self.caminho_arquivo_csv, encoding="utf-8") as arquivo:
                linhas = arquivo.readlines()
        except UnicodeDecodeError as erro:
            raise ArquivoVnaInvalidoError(
                _("O arquivo não é um texto CSV válido.")
            ) from erro

        if len(linhas) <= INDICE_ULTIMO_PONTO:
            raise ArquivoVnaInvalidoError(
                _(
                    "O arquivo possui %(linhas)s linhas; são esperadas "
                    "%(esperadas)s.",
                    linhas=len(linhas),
                    esperadas=INDICE_ULTIMO_PONTO + 1,
                )
            )
        if not linhas[INDICE_LINHA_COLUNAS].lower().startswith("frequency("):
            raise ArquivoVnaInvalidoError(
                _(
                    "Cabeçalho não reconhecido: a linha 15 deveria conter as "
                    "colunas frequency, e', e'', u' e u''."
                )
            )
        return linhas

    @staticmethod
    def _extrair_metadados(linhas: list[str]) -> MetadadosVna:
        """Lê os metadados das posições fixas do cabeçalho do VNA."""
        try:
            metadados = MetadadosVna(
                frequencia_corte=float(linhas[7][19:28]),
                unidade_frequencia=linhas[7][28:31],
                # Comprimento do suporte da amostra = offset da amostra
                comprimento_suporte_amostra=float(linhas[8][22:31]),
                distancia_amostra=float(linhas[9][21:29]),
                espessura_amostra=float(linhas[10][19:27]),
                ifbw=float(linhas[11][7:18]),
                power=float(linhas[12][8:16]),
                frequencia_inicial=float(linhas[LINHAS_CABECALHO][:15]),
                frequencia_final=float(linhas[INDICE_ULTIMO_PONTO][0:15]),
            )
        except ValueError as erro:
            raise ArquivoVnaInvalidoError(
                _(
                    "Não foi possível ler as informações do cabeçalho "
                    "do arquivo."
                )
            ) from erro

        if metadados.unidade_frequencia not in FATORES_FREQUENCIA_HZ:
            raise ArquivoVnaInvalidoError(
                _(
                    "Unidade de frequência não reconhecida: %(unidade)s.",
                    unidade=repr(metadados.unidade_frequencia),
                )
            )
        return metadados

    @staticmethod
    def _extrair_linhas_dados(linhas: list[str]) -> list[list[str]]:
        """Colunas de cada ponto medido, validadas."""
        # Pula o cabeçalho e descarta a linha em branco final que o VNA
        # sempre gera
        linhas_dados = list(csv.reader(linhas[LINHAS_CABECALHO:]))[:-1]

        for numero_linha, colunas in enumerate(
            linhas_dados, start=LINHAS_CABECALHO + 1
        ):
            if not _linha_de_dados_valida(colunas):
                raise ArquivoVnaInvalidoError(
                    _(
                        "Linha %(linha)s do arquivo não contém os %(colunas)s "
                        "valores numéricos esperados.",
                        linha=numero_linha,
                        colunas=COLUNAS_POR_PONTO,
                    )
                )
        return linhas_dados

    def _gravar_txt(self, linhas_dados: list[list[str]]) -> None:
        """Grava um ponto medido por linha, colunas separadas por TAB."""
        with open(self.caminho_arquivo_txt, "w", encoding="utf-8") as arquivo:
            for colunas in linhas_dados:
                arquivo.write("\t".join(colunas).strip() + "\n")
