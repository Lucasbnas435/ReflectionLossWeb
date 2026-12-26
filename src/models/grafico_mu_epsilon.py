from flask_babel import gettext as _
from matplotlib.figure import Figure

from src.models.grafico import (
    ESPESSURA_LINHA,
    TAMANHO_FIGURA,
    ArquivoDownload,
    Grafico,
)


class GraficoMuEpsilon(Grafico):
    """
    Permissividade elétrica (epsilon) e permeabilidade magnética (mu)
    relativas em função da frequência.
    """

    def gerar_png(self, escala: float = 1.0) -> bytes:
        dados = self._ler_dados_arquivo_txt()
        frequencia = dados[:, 0]

        fig = Figure(figsize=TAMANHO_FIGURA)
        subgraficos = [
            ("\u03b5", _("Permissividade Elétrica Relativa (εᵣ)"), 1),
            ("\u00b5", _("Permeabilidade Magnética Relativa (µᵣ)"), 3),
        ]
        for posicao, (simbolo, rotulo_y, coluna) in enumerate(
            subgraficos, start=1
        ):
            ax = fig.add_subplot(1, 2, posicao)
            for deslocamento, sufixo in ((0, "'"), (1, "''")):
                ax.plot(
                    frequencia,
                    dados[:, coluna + deslocamento],
                    label=f"{simbolo}{sufixo}",
                    linewidth=ESPESSURA_LINHA,
                )
            ax.set_xlabel(self._rotulo_frequencia())
            ax.set_ylabel(rotulo_y)
            ax.set_title(
                self._titulo_arquivo()
                + "\n"
                + _(
                    "Gráfico %(simbolo)s' vs. %(simbolo)s'' em função da "
                    "Frequência",
                    simbolo=simbolo,
                )
            )
            ax.legend()
            ax.grid(True)

        return self._figura_em_png(fig, escala)

    def gerar_download(self) -> ArquivoDownload:
        with open(
            self._caminho_arquivo_txt, encoding="utf-8"
        ) as arquivo_txt_original:
            # Mantém os valores como exportados pelo VNA, separados por TAB
            linhas = [
                "\t".join(linha.split()) + "\n"
                for linha in arquivo_txt_original
                if linha.strip()
            ]

        # Cabeçalho do arquivo enviado para download
        cabecalho = f"F({self._unidade_frequencia})\te'\te''\tmu'\tmu''\n"
        return ArquivoDownload(
            conteudo=(cabecalho + "".join(linhas)).encode("utf-8"),
            nome=f"{self._prefixo_download()}_mu_epsilon.txt",
        )
