import logging
import shutil
from datetime import datetime

from matplotlib.figure import Figure
import numpy as np

from src.utils.caminhos import pasta_graficos_gerados, pasta_saidas
from src.models.grafico_reflection_loss import GraficoReflectionLoss

logger = logging.getLogger(__name__)


class GraficoEspessuraVariavel(GraficoReflectionLoss):
    def plotar_grafico(
        self, inicio: float = 1.0, fim: float = 10.0, passo: float = 1.0
    ):
        conteudo_arquivo_txt = self._ler_dados_arquivo_txt()

        logger.info("Gerando gráfico de perda por reflexão com espessura variável.")
        fig = Figure(figsize=(10, 5))
        ax = fig.subplots()

        menor_rl_global = float("inf")
        espessura_menor_rl = float("inf")

        for espessura in np.arange(inicio, fim, passo):
            espessura = round(espessura, 3)

            frequencias_plotagem, s11_v = self._calcular_rl(
                conteudo_arquivo_txt=conteudo_arquivo_txt,
                espessura_amostra=espessura,
            )

            menor_rl_da_curva = min(s11_v)
            if menor_rl_da_curva < menor_rl_global:
                menor_rl_global = menor_rl_da_curva
                espessura_menor_rl = espessura

            # Dados para serem plotados em uma linha individual
            ax.plot(frequencias_plotagem, s11_v, label=str(espessura))

        # Plotando grafico final com todas as linhas
        ax.legend(title="Espessura (mm)")
        ax.set_xlabel(f"Frequência ({self._unidade_frequencia})")
        ax.set_ylabel("Perda por Reflexão (dB)")
        ax.set_title(f"Arquivo: {self._nome_arquivo_csv}")

        nome_arquivo_imagem = (
            f"rl_epessura_variavel_{self._identificador_arquivo}.png"
        )
        caminho_imagem = str(pasta_graficos_gerados() / nome_arquivo_imagem)
        fig.savefig(caminho_imagem)
        logger.info("Gráfico de espessura variável gerado com sucesso.")

        dados_plotagem = {
            "espessura_menor_rl": espessura_menor_rl,
            "caminho_imagem": caminho_imagem,
            "nome_arquivo_imagem": nome_arquivo_imagem,
            "timestamp": datetime.now().timestamp(),  # usado para cache busting
        }
        return dados_plotagem

    def baixar_dados_grafico(
        self,
        inicio: float = 1.0,
        fim: float = 10.0,
        passo: float = 1.0,
    ):
        logger.info(
            "Gerando arquivo com dados do gráfico de espessura variável para download."
        )
        # Pasta exclusiva desta exportação, recriada a cada download, para que o
        # ZIP contenha apenas as espessuras da faixa solicitada
        pasta_arquivos_saida = (
            pasta_saidas(self._identificador_arquivo) / "espessura_variavel"
        )
        shutil.rmtree(pasta_arquivos_saida, ignore_errors=True)
        pasta_arquivos_saida.mkdir(parents=True)
        pasta_arquivos_saida = str(pasta_arquivos_saida)

        frequencias_agrupamento = (
            list()
        )  # armazena as frequencias (valores x) do gráfico para gerar arquivo único
        s11_v_agrupadas = []  # armazena todos os valores de RL do gráfico

        cabecalho_arquivo_agrupado = f"Freq({self._unidade_frequencia})"

        for espessura in np.arange(inicio, fim, passo):
            espessura = round(espessura, 3)
            cabecalho_arquivo_agrupado += f"\t{espessura}mm"
            # Criando arquivo individual para cada espessura
            with open(
                f"{pasta_arquivos_saida}/mm_{espessura}mm.txt",
                "w",
                encoding="utf-8",
            ) as arquivo_grafico_individual:
                # Cabeçalho do arquivo enviado para download
                arquivo_grafico_individual.write(
                    f"Frequência({self._unidade_frequencia}) RL(dB)"
                )

                frequencias_plotagem, s11_v = self._calcular_rl(
                    conteudo_arquivo_txt=self._ler_dados_arquivo_txt(),
                    espessura_amostra=espessura,
                )

                # Salva dados para arquivo com todas as espessuras
                frequencias_agrupamento = frequencias_plotagem
                s11_v_agrupadas.append(s11_v)

                # Grava dados no arquivo individual
                for frequencia, rl in zip(frequencias_plotagem, s11_v):
                    arquivo_grafico_individual.write(
                        f"\n{frequencia:.6f}\t{rl:.6f}"
                    )

        dados_grafico_agrupado = [frequencias_agrupamento] + s11_v_agrupadas

        # Criando arquivo único com todas as espessuras
        with open(
            f"{pasta_arquivos_saida}/todos.txt",
            "w",
            encoding="utf-8",
        ) as arquivo_grafico_agrupado:
            arquivo_grafico_agrupado.write(cabecalho_arquivo_agrupado + "\n")
            for linha in zip(*dados_grafico_agrupado):
                valores = (float(valor) for valor in linha)
                arquivo_grafico_agrupado.write(
                    "\t".join(f"{v:.6f}" for v in valores) + "\n"
                )

        logger.info(
            "Arquivo com dados do gráfico de espessura variável gerado com sucesso."
        )
        return pasta_arquivos_saida
