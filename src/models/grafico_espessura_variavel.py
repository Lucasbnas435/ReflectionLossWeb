import logging
import shutil
from typing import Any

import numpy as np

from src.models.grafico_reflection_loss import GraficoReflectionLoss
from src.utils.caminhos import pasta_saidas

logger = logging.getLogger(__name__)


class GraficoEspessuraVariavel(GraficoReflectionLoss):
    """RL para várias espessuras, de ``inicio`` a ``fim`` (exclusivo) com ``passo``."""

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
        return [
            round(float(espessura), 3)
            for espessura in np.arange(self._inicio, self._fim, self._passo)
        ]

    def plotar_grafico(self) -> dict[str, Any]:
        dados_plotagem, espessura_menor_rl = self._plotar_curvas(
            self._ler_dados_arquivo_txt(),
            self._espessuras(),
            "rl_espessura_variavel",
        )
        dados_plotagem["espessura_menor_rl"] = espessura_menor_rl
        return dados_plotagem

    def baixar_dados_grafico(self) -> str:
        # Pasta exclusiva desta exportação, recriada a cada download, para que o
        # ZIP contenha apenas as espessuras da faixa solicitada
        pasta_arquivos_saida = (
            pasta_saidas(self._identificador_arquivo) / "espessura_variavel"
        )
        shutil.rmtree(pasta_arquivos_saida, ignore_errors=True)
        pasta_arquivos_saida.mkdir(parents=True)

        dados = self._ler_dados_arquivo_txt()
        frequencias = dados[:, 0]
        espessuras = self._espessuras()
        curvas_rl = []

        for espessura in espessuras:
            frequencias, rl = self._calcular_rl(dados, espessura)
            curvas_rl.append(rl)
            # Arquivo individual para cada espessura
            self._gravar_curva(
                str(pasta_arquivos_saida / f"mm_{espessura}mm.txt"),
                frequencias,
                rl,
            )

        # Arquivo único com todas as espessuras
        cabecalho = f"Freq({self._unidade_frequencia})" + "".join(
            f"\t{espessura}mm" for espessura in espessuras
        )
        with open(
            pasta_arquivos_saida / "todos.txt", "w", encoding="utf-8"
        ) as arquivo_grafico_agrupado:
            arquivo_grafico_agrupado.write(cabecalho + "\n")
            for linha in zip(frequencias, *curvas_rl):
                arquivo_grafico_agrupado.write(
                    "\t".join(f"{valor:.6f}" for valor in linha) + "\n"
                )

        logger.info("Arquivos de espessura variável gerados.")
        return str(pasta_arquivos_saida)
