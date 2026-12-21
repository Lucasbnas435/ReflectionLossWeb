import logging
from datetime import datetime
from matplotlib.figure import Figure

from src.utils.caminhos import pasta_graficos_gerados, pasta_saidas
from src.models.grafico_reflection_loss import GraficoReflectionLoss

logger = logging.getLogger(__name__)


class GraficoEspessuraFixa(GraficoReflectionLoss):
    def __init__(
        self,
        nome_arquivo_csv: str,
        caminho_arquivo_txt: str,
        unidade_frequencia: str,
        identificador_arquivo: str,
        espessura_amostra: float,
    ):
        super().__init__(
            nome_arquivo_csv=nome_arquivo_csv,
            caminho_arquivo_txt=caminho_arquivo_txt,
            unidade_frequencia=unidade_frequencia,
            identificador_arquivo=identificador_arquivo,
        )
        self._espessura_amostra = espessura_amostra

    def plotar_grafico(self) -> dict:
        conteudo_arquivo_txt = self._ler_dados_arquivo_txt()

        frequencias_plotagem, s11_v = self._calcular_rl(
            conteudo_arquivo_txt=conteudo_arquivo_txt,
            espessura_amostra=self._espessura_amostra,
        )

        logger.info("Gerando gráfico de perda por reflexão com espessura fixa.")
        fig = Figure(figsize=(10, 5))
        ax = fig.subplots()
        ax.plot(
            frequencias_plotagem, s11_v, label=str(self._espessura_amostra)
        )  # Dados para serem plotados
        ax.legend(title="Espessura (mm)")
        ax.set_xlabel(f"Frequência ({self._unidade_frequencia})")
        ax.set_ylabel("Perda por Reflexão (dB)")
        ax.set_title(f"Arquivo: {self._nome_arquivo_csv}")

        nome_arquivo_imagem = (
            f"rl_epessura_fixa_{self._identificador_arquivo}.png"
        )

        caminho_imagem = str(pasta_graficos_gerados() / nome_arquivo_imagem)
        fig.savefig(caminho_imagem)
        logger.info("Gráfico de espessura fixa gerado com sucesso.")

        dados_plotagem = {
            "caminho_imagem": caminho_imagem,
            "nome_arquivo_imagem": nome_arquivo_imagem,
            "timestamp": datetime.now().timestamp(),  # usado para cache busting
        }
        return dados_plotagem

    def baixar_dados_grafico(self):
        logger.info(
            "Gerando arquivo com dados do gráfico de espessura fixa para download."
        )
        pasta_arquivo = str(pasta_saidas(self._identificador_arquivo))

        caminho_arquivo = (
            f"{pasta_arquivo}/mm_{round(self._espessura_amostra, 2)}mm.txt"
        )
        with open(
            caminho_arquivo,
            "w",
            encoding="utf-8",
        ) as arquivo_dados_grafico:
            # Cabeçalho do arquivo enviado para download
            arquivo_dados_grafico.write(
                f"Frequência({self._unidade_frequencia}) RL(dB)"
            )

            frequencias_plotagem, s11_v = self._calcular_rl(
                conteudo_arquivo_txt=self._ler_dados_arquivo_txt(),
                espessura_amostra=self._espessura_amostra,
            )

            for frequencia, rl in zip(frequencias_plotagem, s11_v):
                arquivo_dados_grafico.write(f"\n{frequencia:.6f}\t{rl:.6f}")

        logger.info(
            "Arquivo com dados do gráfico de espessura fixa gerado com sucesso."
        )
        return caminho_arquivo
