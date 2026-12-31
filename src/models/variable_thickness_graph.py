from src.models.graph import DownloadFile
from src.models.reflection_loss_graph import ReflectionLossGraph
from src.services.zip_service import create_zip
from src.utils.text_table import format_table
from src.utils.thicknesses import generate_thicknesses


class VariableThicknessGraph(ReflectionLossGraph):
    """RL for several thicknesses, from ``start`` to ``end`` (included)."""

    def __init__(
        self,
        csv_file_name: str,
        txt_path: str,
        frequency_unit: str,
        file_id: str,
        start: float = 1.0,
        end: float = 10.0,
        step: float = 1.0,
    ):
        """
        Args:
            csv_file_name: Name of the csv file uploaded by the user.
            txt_path: Path of the txt file to read.
            frequency_unit: Unit of the frequency.
            file_id: Unique id of the upload.
            start: Start thickness, in mm.
            end: End thickness (included), in mm.
            step: Step between the thicknesses, in mm.
        """
        super().__init__(
            csv_file_name=csv_file_name,
            txt_path=txt_path,
            frequency_unit=frequency_unit,
            file_id=file_id,
        )
        self._start = start
        self._end = end
        self._step = step

    def _thicknesses(self) -> list[float]:
        """Plotted thicknesses (see ``generate_thicknesses``)."""
        return generate_thicknesses(self._start, self._end, self._step)

    def lowest_rl_thickness(self) -> float:
        """Thickness whose curve reaches the lowest RL value in the range."""
        data = self._read_txt_data()
        return min(
            self._thicknesses(),
            key=lambda thickness: self._calculate_rl(data, thickness)[1].min(),
        )

    def generate_png(self, scale: float = 1.0) -> bytes:
        fig = self._create_curves_figure(
            self._read_txt_data(), self._thicknesses()
        )
        return self._figure_to_png(fig, scale)

    def _download_stem(self) -> str:
        return f"{self._download_prefix()}_rl_{self._start:g}-{self._end:g}_mm"

    def generate_download(self) -> DownloadFile:
        """
        ZIP with one .txt per thickness plus ``all_curves.txt``, which gathers
        every curve in columns.
        """
        data = self._read_txt_data()
        frequencies = data[:, 0]
        thicknesses = self._thicknesses()
        files = {}
        rl_curves = []

        for thickness in thicknesses:
            frequencies, rl = self._calculate_rl(data, thickness)
            rl_curves.append(rl)
            files[f"{thickness}_mm.txt"] = self._curve_text(frequencies, rl)

        header = [f"Frequency({self._frequency_unit})"] + [
            f"{thickness}mm" for thickness in thicknesses
        ]
        files["all_curves.txt"] = format_table(
            header,
            (
                [f"{value:.6f}" for value in row]
                for row in zip(frequencies, *rl_curves, strict=True)
            ),
        )

        return DownloadFile(
            content=create_zip(
                {name: text.encode("utf-8") for name, text in files.items()}
            ),
            name=f"{self._download_stem()}.zip",
            mimetype="application/zip",
        )
