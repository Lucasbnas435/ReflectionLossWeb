from src.models.grafico import ArquivoDownload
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
        """
        Args:
            nome_arquivo_csv: Nome do arquivo csv enviado pelo usuário.
            caminho_arquivo_txt: Caminho do arquivo txt que será lido.
            unidade_frequencia: Unidade de medida da frequência.
            identificador_arquivo: Identificador único do envio.
            espessura_amostra: Espessura da amostra em mm.
        """
        super().__init__(
            nome_arquivo_csv=nome_arquivo_csv,
            caminho_arquivo_txt=caminho_arquivo_txt,
            unidade_frequencia=unidade_frequencia,
            identificador_arquivo=identificador_arquivo,
        )
        self._espessura_amostra = espessura_amostra

    def gerar_png(self, escala: float = 1.0) -> bytes:
        return self._png_espessura_unica(self._espessura_amostra, escala)

    def gerar_download(self) -> ArquivoDownload:
        return self._download_espessura_unica(self._espessura_amostra)
