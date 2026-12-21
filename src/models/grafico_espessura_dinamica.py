import logging
from datetime import datetime

from matplotlib.figure import Figure

from src.utils.caminhos import pasta_graficos_gerados, pasta_saidas
from src.models.grafico_reflection_loss import GraficoReflectionLoss

logger = logging.getLogger(__name__)


class GraficoEspessuraDinamica(GraficoReflectionLoss):
    def plotar_grafico(
        self,
        espessura_amostra: float = 1.0,
        inicio_slider: float = 1.0,
        fim_slider: float = 10.0,
    ):
        conteudo_arquivo_txt = self._ler_dados_arquivo_txt()

        frequencias_plotagem, s11_v = self._calcular_rl(
            conteudo_arquivo_txt=conteudo_arquivo_txt,
            espessura_amostra=espessura_amostra,
        )

        logger.info("Gerando gráfico de perda por reflexão com espessura dinâmica.")
        fig = Figure(figsize=(10, 5))
        ax = fig.subplots()
        ax.plot(frequencias_plotagem, s11_v, label=str(espessura_amostra))
        ax.legend(title="Espessura (mm)")
        ax.set_xlabel(f"Frequência ({self._unidade_frequencia})")
        ax.set_ylabel("Perda por Reflexão (dB)")
        ax.set_title(f"Arquivo: {self._nome_arquivo_csv}")

        nome_arquivo_imagem = (
            f"rl_epessura_dinamica_{self._identificador_arquivo}.png"
        )

        caminho_imagem = str(pasta_graficos_gerados() / nome_arquivo_imagem)
        fig.savefig(caminho_imagem)
        logger.info("Gráfico de espessura dinâmica gerado com sucesso.")

        dados_plotagem = {
            "caminho_imagem": caminho_imagem,
            "nome_arquivo_imagem": nome_arquivo_imagem,
            "espessura_amostra": espessura_amostra,
            "timestamp": datetime.now().timestamp(),  # usado para cache busting
            "inicio_slider": inicio_slider,
            "fim_slider": fim_slider,
        }
        return dados_plotagem

    def baixar_dados_grafico(
        self,
        espessura_amostra: float = 1.0,
    ):
        logger.info(
            "Gerando arquivo com dados do gráfico de espessura dinâmica para download."
        )
        pasta_arquivo = str(pasta_saidas(self._identificador_arquivo))

        caminho_arquivo = (
            f"{pasta_arquivo}/mm_{round(espessura_amostra, 2)}mm.txt"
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
                espessura_amostra=espessura_amostra,
            )

            for frequencia, rl in zip(frequencias_plotagem, s11_v):
                arquivo_dados_grafico.write(f"\n{frequencia:.6f}\t{rl:.6f}")
        logger.info(
            "Arquivo com dados do gráfico de espessura dinâmica gerado com sucesso."
        )
        return caminho_arquivo
