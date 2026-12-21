import logging
from typing import Any

from matplotlib.figure import Figure

from src.interfaces.grafico import TAMANHO_FIGURA, Grafico
from src.utils.caminhos import pasta_saidas

logger = logging.getLogger(__name__)


class GraficoMuEpsilon(Grafico):
    """
    Permissividade elétrica (epsilon) e permeabilidade magnética (mu)
    relativas em função da frequência.
    """

    def plotar_grafico(self) -> dict[str, Any]:
        dados = self._ler_dados_arquivo_txt()
        frequencia = dados[:, 0]

        fig = Figure(figsize=TAMANHO_FIGURA)
        subgraficos = [
            ("\u03b5", "Permissividade Elétrica Relativa (\u03b5\u1d63)", 1),
            ("\u00b5", "Permeabilidade Magnética Relativa (\u00b5\u1d63)", 3),
        ]
        for posicao, (simbolo, rotulo_y, coluna) in enumerate(
            subgraficos, start=1
        ):
            ax = fig.add_subplot(1, 2, posicao)
            ax.plot(frequencia, dados[:, coluna], label=f"{simbolo}'")
            ax.plot(frequencia, dados[:, coluna + 1], label=f"{simbolo}''")
            ax.set_xlabel(self._rotulo_frequencia())
            ax.set_ylabel(rotulo_y)
            ax.set_title(
                f"Arquivo: {self._nome_arquivo_csv}\n"
                f"Gráfico {simbolo}' vs. {simbolo}'' em função da Frequência"
            )
            ax.legend()
            ax.grid(True)

        return self._salvar_figura(fig, "mu_epsilon")

    def baixar_dados_grafico(self) -> str:
        caminho_arquivo = str(
            pasta_saidas(self._identificador_arquivo)
            / f"mu_epsilon_{self._identificador_arquivo}.txt"
        )

        with open(
            self._caminho_arquivo_txt, "r", encoding="utf-8"
        ) as arquivo_txt_original:
            # Mantém os valores como exportados pelo VNA, separados por TAB
            linhas = [
                "\t".join(linha.split()) + "\n"
                for linha in arquivo_txt_original
                if linha.strip()
            ]

        with open(
            caminho_arquivo, "w", encoding="utf-8"
        ) as arquivo_dados_grafico:
            # Cabeçalho do arquivo enviado para download
            arquivo_dados_grafico.write(
                f"F({self._unidade_frequencia})\te'\te''\tmu'\tmu''\n"
            )
            arquivo_dados_grafico.writelines(linhas)

        logger.info("Arquivo de dados gerado em %s.", caminho_arquivo)
        return caminho_arquivo
