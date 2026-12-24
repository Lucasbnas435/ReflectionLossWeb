from src.models.grafico import ArquivoDownload
from src.models.grafico_reflection_loss import GraficoReflectionLoss
from src.services.zip_service import criar_zip
from src.utils.espessuras import gerar_espessuras


class GraficoEspessuraVariavel(GraficoReflectionLoss):
    """RL para várias espessuras, de ``inicio`` a ``fim`` (inclusive)."""

    def __init__(
        self,
        nome_arquivo_csv: str,
        caminho_arquivo_txt: str,
        unidade_frequencia: str,
        identificador_arquivo: str,
        inicio: float = 1.0,
        fim: float = 10.0,
        passo: float = 1.0,
    ):
        """
        Args:
            nome_arquivo_csv: Nome do arquivo csv enviado pelo usuário.
            caminho_arquivo_txt: Caminho do arquivo txt que será lido.
            unidade_frequencia: Unidade de medida da frequência.
            identificador_arquivo: Identificador único do envio.
            inicio: Espessura inicial, em mm.
            fim: Espessura final (incluída), em mm.
            passo: Variação entre as espessuras, em mm.
        """
        super().__init__(
            nome_arquivo_csv=nome_arquivo_csv,
            caminho_arquivo_txt=caminho_arquivo_txt,
            unidade_frequencia=unidade_frequencia,
            identificador_arquivo=identificador_arquivo,
        )
        self._inicio = inicio
        self._fim = fim
        self._passo = passo

    def _espessuras(self) -> list[float]:
        """Espessuras plotadas (ver ``gerar_espessuras``)."""
        return gerar_espessuras(self._inicio, self._fim, self._passo)

    def espessura_menor_rl(self) -> float:
        """Espessura cuja curva atinge o menor valor de RL na faixa."""
        dados = self._ler_dados_arquivo_txt()
        return min(
            self._espessuras(),
            key=lambda espessura: self._calcular_rl(dados, espessura)[1].min(),
        )

    def gerar_png(self, escala: float = 1.0) -> bytes:
        fig = self._criar_figura_curvas(
            self._ler_dados_arquivo_txt(), self._espessuras()
        )
        return self._figura_em_png(fig, escala)

    def gerar_download(self) -> ArquivoDownload:
        """
        ZIP com um .txt por espessura e o ``todos.txt``, que reúne todas as
        curvas em colunas.
        """
        dados = self._ler_dados_arquivo_txt()
        frequencias = dados[:, 0]
        espessuras = self._espessuras()
        arquivos = {}
        curvas_rl = []

        for espessura in espessuras:
            frequencias, rl = self._calcular_rl(dados, espessura)
            curvas_rl.append(rl)
            arquivos[f"mm_{espessura}mm.txt"] = self._texto_curva(
                frequencias, rl
            )

        cabecalho = f"Freq({self._unidade_frequencia})" + "".join(
            f"\t{espessura}mm" for espessura in espessuras
        )
        linhas = [cabecalho]
        linhas += [
            "\t".join(f"{valor:.6f}" for valor in linha)
            for linha in zip(frequencias, *curvas_rl, strict=True)
        ]
        arquivos["todos.txt"] = "\n".join(linhas) + "\n"

        return ArquivoDownload(
            conteudo=criar_zip(
                {
                    nome: texto.encode("utf-8")
                    for nome, texto in arquivos.items()
                }
            ),
            nome=(
                f"{self._prefixo_download()}_rl_"
                f"{self._inicio:g}-{self._fim:g}mm.zip"
            ),
            mimetype="application/zip",
        )
