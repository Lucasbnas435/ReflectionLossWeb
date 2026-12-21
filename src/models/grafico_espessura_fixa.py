from typing import Any

from src.models.grafico_reflection_loss import GraficoReflectionLoss


class GraficoEspessuraFixa(GraficoReflectionLoss):
    """RL para a espessura da amostra informada no arquivo do VNA."""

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

    def plotar_grafico(self) -> dict[str, Any]:
        return self._plotar_espessura_unica(
            self._espessura_amostra, "rl_espessura_fixa"
        )

    def baixar_dados_grafico(self) -> str:
        return self._baixar_espessura_unica(self._espessura_amostra)
