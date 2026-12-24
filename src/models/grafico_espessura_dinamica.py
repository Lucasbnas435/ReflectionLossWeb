from src.interfaces.grafico import ArquivoDownload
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

    def parametros_slider(self) -> dict[str, float]:
        """Espessura escolhida e faixa do slider, para montar a página."""
        return {
            "espessura_amostra": self._espessura_amostra,
            "inicio_slider": self._inicio_slider,
            "fim_slider": self._fim_slider,
        }

    def gerar_png(self) -> bytes:
        return self._png_espessura_unica(self._espessura_amostra)

    def gerar_download(self) -> ArquivoDownload:
        return self._download_espessura_unica(self._espessura_amostra)
