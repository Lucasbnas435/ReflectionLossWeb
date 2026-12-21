import logging
from datetime import datetime
from matplotlib.figure import Figure
import numpy as np

from src.utils.caminhos import pasta_graficos_gerados, pasta_saidas
from src.interfaces.grafico import Grafico

logger = logging.getLogger(__name__)


class GraficoMuEpsilon(Grafico):
    def __init__(
        self,
        nome_arquivo_csv: str,
        caminho_arquivo_txt: str,
        unidade_frequencia: str,
        identificador_arquivo: str,
    ):
        self._nome_arquivo_csv = nome_arquivo_csv
        self._caminho_arquivo_txt = caminho_arquivo_txt
        self._unidade_frequencia = unidade_frequencia
        self._identificador_arquivo = identificador_arquivo

    def _ler_dados_arquivo_txt(self) -> tuple:
        logger.info("Lendo dados do arquivo txt para plotar mu e epsilon.")
        try:
            dados = np.loadtxt(self._caminho_arquivo_txt)
        except Exception as e:
            logger.info(f"Erro ao ler arquivo txt para plotar mu e epsilon: {e}")
            raise

        logger.info("Extraindo dados de mu e epsilon")
        frequencia = dados[:, 0]
        epsilon = dados[:, 1]
        epsilon_prime = dados[:, 2]
        mu = dados[:, 3]
        mu_prime = dados[:, 4]

        return frequencia, epsilon, epsilon_prime, mu, mu_prime

    def plotar_grafico(self):
        frequencia, epsilon, epsilon_prime, mu, mu_prime = (
            self._ler_dados_arquivo_txt()
        )

        logger.info("Iniciando plotagem do gráfico de permissividade elétrica")
        fig = Figure(figsize=(10, 5))
        ax = fig.add_subplot(1, 2, 1)
        ax.plot(frequencia, epsilon, label="\u03b5'")
        ax.plot(frequencia, epsilon_prime, label="\u03b5''")
        ax.set_xlabel(f"Frequência ({self._unidade_frequencia})")
        ax.set_ylabel("Permissividade Elétrica Relativa (\u03b5\u1d63)")
        ax.set_title(
            f"Arquivo: {self._nome_arquivo_csv}\nGráfico \u03b5' vs. \u03b5'' em função da Frequência"
        )
        ax.legend()
        ax.grid(True)
        logger.info("Plotagem do gráfio de permissividade elétrica finalizada")

        logger.info("Iniciando plotagem do gráfico de permeabilidade magnética")
        ax = fig.add_subplot(1, 2, 2)
        ax.plot(frequencia, mu, label="\u00b5'")
        ax.plot(frequencia, mu_prime, label="\u00b5''")
        ax.set_xlabel(f"Frequência ({self._unidade_frequencia})")
        ax.set_ylabel("Permeabilidade Magnética Relativa (\u00b5\u1d63)")
        ax.set_title(
            f"Arquivo: {self._nome_arquivo_csv}\nGráfico \u00b5' vs. \u00b5'' em função da Frequência"
        )
        ax.legend()
        ax.grid(True)
        logger.info("Plotagem do gráfico de permeabilidade magnética finalizada")

        nome_arquivo_imagem = f"mi_epsilon_{self._identificador_arquivo}.png"
        caminho_imagem = str(pasta_graficos_gerados() / nome_arquivo_imagem)
        fig.savefig(caminho_imagem)

        dados_plotagem = {
            "nome_arquivo_imagem": nome_arquivo_imagem,
            "timestamp": datetime.now().timestamp(),  # usado para cache busting
        }

        return dados_plotagem

    def baixar_dados_grafico(self):
        logger.info(
            "Gerando arquivo com dados do gráfico de permeabilidade magnética e permissividade elétrica para download."
        )
        pasta_arquivo = str(pasta_saidas(self._identificador_arquivo))

        caminho_arquivo = (
            f"{pasta_arquivo}/mu_epsilon_{self._identificador_arquivo}.txt"
        )

        with open(
            self._caminho_arquivo_txt, "r", encoding="utf-8"
        ) as arquivo_txt_original:
            linhas = arquivo_txt_original.readlines()

        with open(
            caminho_arquivo, "w", encoding="utf-8"
        ) as arquivo_dados_grafico:
            # Cabeçalho do arquivo enviado para download
            arquivo_dados_grafico.write(
                f"F({self._unidade_frequencia})\t    e'\t\t    e''\t\t    mu'\t\t    mu''\n"
            )
            arquivo_dados_grafico.writelines(linhas)

        logger.info(
            "Arquivo com dados do gráfico de permeabilidade magnética e permissividade elétrica gerado com sucesso."
        )
        return caminho_arquivo
