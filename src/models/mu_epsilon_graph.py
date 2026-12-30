from flask_babel import gettext as _
from matplotlib.figure import Figure

from src.models.graph import (
    FIGURE_SIZE,
    LINE_WIDTH,
    DownloadFile,
    Graph,
)
from src.utils.text_table import format_table


class MuEpsilonGraph(Graph):
    """
    Relative electric permittivity (epsilon) and magnetic permeability (mu)
    versus frequency.
    """

    def generate_png(self, scale: float = 1.0) -> bytes:
        data = self._read_txt_data()
        frequency = data[:, 0]

        fig = Figure(figsize=FIGURE_SIZE)
        subplots = [
            ("\u03b5", _("Relative Electric Permittivity (εᵣ)"), 1),
            ("\u00b5", _("Relative Magnetic Permeability (µᵣ)"), 3),
        ]
        for position, (symbol, y_label, column) in enumerate(
            subplots, start=1
        ):
            ax = fig.add_subplot(1, 2, position)
            for offset, suffix in ((0, "'"), (1, "''")):
                ax.plot(
                    frequency,
                    data[:, column + offset],
                    label=f"{symbol}{suffix}",
                    linewidth=LINE_WIDTH,
                )
            ax.set_xlabel(self._frequency_label())
            ax.set_ylabel(y_label)
            ax.set_title(
                self._file_title()
                + "\n"
                + _(
                    "%(symbol)s' and %(symbol)s'' versus Frequency",
                    symbol=symbol,
                )
            )
            ax.legend()
            ax.grid(True)

        return self._figure_to_png(fig, scale)

    def _download_stem(self) -> str:
        return f"{self._download_prefix()}_mu_epsilon"

    def generate_download(self) -> DownloadFile:
        with open(self._txt_path, encoding="utf-8") as original_txt:
            # Keeps the values as exported by the VNA
            rows = [line.split() for line in original_txt if line.strip()]

        header = [
            f"Frequency({self._frequency_unit})",
            "e'",
            "e''",
            "mu'",
            "mu''",
        ]
        return DownloadFile(
            content=format_table(header, rows).encode("utf-8"),
            name=f"{self._download_stem()}.txt",
        )
