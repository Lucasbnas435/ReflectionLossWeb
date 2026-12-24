from typing import Any

from src.models.grafico_reflection_loss import GraficoReflectionLoss


class GraficoEspessuraDinamica(GraficoReflectionLoss):
    """
    RL para uma espessura escolhida pelo usuário em um slider, limitado à
    faixa entre ``inicio_slider`` e ``fim_slider``.
    """

    def __init__(
        self,
        nome_arquivo_csv: str,
        caminho_arquivo_txt: str,
        unidade_frequencia: str,
        identificador_arquivo: str,
        espessura_amostra: float = 1.0,
        inicio_slider: float = 1.0,
        fim_slider: float = 10.0,
    ):
        super().__init__(
            nome_arquivo_csv=nome_arquivo_csv,
            caminho_arquivo_txt=caminho_arquivo_txt,
            unidade_frequencia=unidade_frequencia,
            identificador_arquivo=identificador_arquivo,
        )
        self._espessura_amostra = espessura_amostra
        self._inicio_slider = inicio_slider
        self._fim_slider = fim_slider

    def plotar_grafico(self) -> dict[str, Any]:
        dados_plotagem = self._plotar_espessura_unica(
            self._espessura_amostra, "rl_espessura_dinamica"
        )
        dados_plotagem.update(
            {
                "espessura_amostra": self._espessura_amostra,
                "inicio_slider": self._inicio_slider,
                "fim_slider": self._fim_slider,
            }
        )
        return dados_plotagem

    def gerar_png(self) -> bytes:
        """
        Gera apenas a imagem PNG do gráfico, em memória. Usado para atualizar
        o gráfico quando o slider é movido, sem recarregar a página.
        """
        fig, _ = self._criar_figura_curvas(
            self._ler_dados_arquivo_txt(), [self._espessura_amostra]
        )
        return self._figura_em_png(fig)

    def baixar_dados_grafico(self) -> str:
        return self._baixar_espessura_unica(self._espessura_amostra)
