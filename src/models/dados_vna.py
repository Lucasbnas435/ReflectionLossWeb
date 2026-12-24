import csv
import logging

from src.exceptions import ArquivoVnaInvalidoError
from src.utils.caminhos import caminho_csv_enviado, caminho_txt_gerado
from src.utils.unidades import FATORES_FREQUENCIA_HZ

logger = logging.getLogger(__name__)

# Estrutura fixa do arquivo exportado pelo VNA
LINHAS_CABECALHO = 15  # linhas antes do primeiro ponto medido
INDICE_LINHA_COLUNAS = 14  # "frequency(GHz),e',e'',u',u''"
INDICE_ULTIMO_PONTO = 1615  # 1601 pontos medidos (linhas 15 a 1615)
COLUNAS_POR_PONTO = 5


def _linha_de_dados_valida(colunas: list[str]) -> bool:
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
    Dados extraídos do arquivo de um VNA (Vector Network Analyzer).
    """

    def __init__(self, identificador_arquivo: str):
        self.__identificador_arquivo = identificador_arquivo
        self.__caminho_arquivo_csv = str(
            caminho_csv_enviado(identificador_arquivo)
        )
        self.__caminho_arquivo_txt = str(
            caminho_txt_gerado(identificador_arquivo)
        )

    @property
    def identificador_arquivo(self):
        return self.__identificador_arquivo

    @property
    def caminho_arquivo_csv(self):
        return self.__caminho_arquivo_csv

    @property
    def caminho_arquivo_txt(self):
        return self.__caminho_arquivo_txt

    @property
    def frequencia_corte(self):
        return self.__frequencia_corte

    @property
    def unidade_frequencia(self):
        return self.__unidade_frequencia

    @property
    def comprimento_suporte_amostra(self):
        return self.__comprimento_suporte_amostra

    @property
    def distancia_amostra(self):
        return self.__distancia_amostra

    @property
    def espessura_amostra(self):
        return self.__espessura_amostra

    @property
    def ifbw(self):
        return self.__ifbw

    @property
    def power(self):
        return self.__power

    @property
    def nome_banda(self):
        return self.__nome_banda

    def _ler_linhas_csv(self) -> list[str]:
        try:
            with open(
                self.__caminho_arquivo_csv, encoding="utf-8"
            ) as arquivo_csv:
                return arquivo_csv.readlines()
        except UnicodeDecodeError as erro:
            raise ArquivoVnaInvalidoError(
                "O arquivo não é um texto CSV válido."
            ) from erro

    def ler_csv(self):
        logger.info("Lendo arquivo csv %s.", self.__caminho_arquivo_csv)
        conteudo_arquivo_csv = self._ler_linhas_csv()

        if len(conteudo_arquivo_csv) <= INDICE_ULTIMO_PONTO:
            raise ArquivoVnaInvalidoError(
                f"O arquivo possui {len(conteudo_arquivo_csv)} linhas; "
                f"são esperadas {INDICE_ULTIMO_PONTO + 1}."
            )
        if (
            not conteudo_arquivo_csv[INDICE_LINHA_COLUNAS]
            .lower()
            .startswith("frequency(")
        ):
            raise ArquivoVnaInvalidoError(
                "Cabeçalho não reconhecido: a linha 15 deveria conter as "
                "colunas frequency, e', e'', u' e u''."
            )

        try:
            self.__frequencia_corte = float(conteudo_arquivo_csv[7][19:28])
            self.__unidade_frequencia = conteudo_arquivo_csv[7][28:31]

            # Comprimento do suporte da amostra = Offset da amostra
            self.__comprimento_suporte_amostra = float(
                conteudo_arquivo_csv[8][22:31]
            )
            self.__distancia_amostra = float(conteudo_arquivo_csv[9][21:29])
            self.__espessura_amostra = float(conteudo_arquivo_csv[10][19:27])
            self.__ifbw = float(conteudo_arquivo_csv[11][7:18])
            self.__power = float(conteudo_arquivo_csv[12][8:16])
            self.__frequencia_inicial = float(
                conteudo_arquivo_csv[LINHAS_CABECALHO][:15]
            )
            self.__frequencia_final = float(
                conteudo_arquivo_csv[INDICE_ULTIMO_PONTO][0:15]
            )
        except ValueError as erro:
            raise ArquivoVnaInvalidoError(
                "Não foi possível ler as informações do cabeçalho do arquivo."
            ) from erro

        if self.__unidade_frequencia not in FATORES_FREQUENCIA_HZ:
            raise ArquivoVnaInvalidoError(
                "Unidade de frequência não reconhecida: "
                f"{self.__unidade_frequencia!r}."
            )

        # Os limites das bandas estão em GHz; converte da unidade do arquivo
        fator_ghz = FATORES_FREQUENCIA_HZ[self.__unidade_frequencia] / 1e9
        inicial_ghz = self.__frequencia_inicial * fator_ghz
        final_ghz = self.__frequencia_final * fator_ghz
        self.__nome_banda = "Não reconhecida"
        if inicial_ghz >= 8 and final_ghz <= 12.4:
            self.__nome_banda = "Banda X"
        if inicial_ghz >= 12.4 and final_ghz <= 18:
            self.__nome_banda = "Banda Ku"
        if inicial_ghz >= 18 and final_ghz <= 26:
            self.__nome_banda = "Banda K"
        if inicial_ghz >= 26 and final_ghz <= 40:
            self.__nome_banda = "Banda Ka"
        logger.info("Informações extraídas do arquivo csv com sucesso.")

    def gerar_arquivo_txt(self):
        logger.info("Gerando arquivo txt %s.", self.__caminho_arquivo_txt)
        with open(self.__caminho_arquivo_csv, encoding="utf-8") as csv_file:
            conteudo_csv = list(csv.reader(csv_file))

        # Pula o cabeçalho e descarta a linha em branco final que o VNA
        # sempre gera
        linhas_dados = conteudo_csv[LINHAS_CABECALHO:][:-1]

        for numero_linha, row in enumerate(
            linhas_dados, start=LINHAS_CABECALHO + 1
        ):
            if not _linha_de_dados_valida(row):
                raise ArquivoVnaInvalidoError(
                    f"Linha {numero_linha} do arquivo não contém os "
                    f"{COLUNAS_POR_PONTO} valores numéricos esperados."
                )

        with open(
            self.__caminho_arquivo_txt, "w", encoding="utf-8"
        ) as txt_file:
            # Formata o conteudo do arquivo csv e escreve no txt
            for row in linhas_dados:
                txt_file.write("\t".join(row).strip() + "\n")
        logger.info("Arquivo txt gerado com sucesso.")
