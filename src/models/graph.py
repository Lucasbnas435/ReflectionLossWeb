"""
Base class of the graphs generated from the VNA data file.

Each graph generates, in memory, the PNG image (``generate_png``) and the
file with the data for download (``generate_download``).
"""

import io
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt
from flask_babel import gettext as _
from matplotlib.figure import Figure
from werkzeug.utils import secure_filename

logger = logging.getLogger(__name__)

FIGURE_SIZE = (10, 5)  # inches; at 100 dpi, 1000 x 500 pixels
BASE_DPI = 100
# Image scales for high-density screens (e.g. Windows at 150%).
# Limited to 1.5x: a 2x version would almost double the rendering time
IMAGE_SCALES = (1.0, 1.5)
# Scale of the exported image (2000 x 1000 pixels, sharp enough for
# documents); rendered only when the user clicks the button
EXPORT_SCALE = 2.0
# Thin line: the measured data is noisy and has 1601 points per curve
LINE_WIDTH = 1.0


@dataclass(frozen=True)
class DownloadFile:
    """File generated in memory to be sent to the user."""

    content: bytes
    name: str
    mimetype: str = "text/plain"


class Graph(ABC):
    """
    Base for the classes that create graphs from the data of the .txt file
    generated from the VNA .csv.

    The parameters specific to each graph are received in the constructor,
    so ``generate_png`` and ``generate_download`` have the same signature in
    every subclass. Nothing is written to disk: images and downloads are
    generated in memory.
    """

    def __init__(
        self,
        csv_file_name: str,
        txt_path: str,
        frequency_unit: str,
        file_id: str,
    ):
        """
        Args:
            csv_file_name: Name of the csv file uploaded by the user.
            txt_path: Path of the txt file to read.
            frequency_unit: Unit of the frequency.
            file_id: Unique id of the upload.
        """
        self._csv_file_name = csv_file_name
        self._txt_path = txt_path
        self._frequency_unit = frequency_unit
        self._file_id = file_id

    def _read_txt_data(self) -> npt.NDArray[np.float64]:
        """
        Reads the data of the .txt file generated from the .csv file
        exported by the Vector Network Analyzer (VNA).

        Returns:
            np.ndarray: Matrix with one row per measured frequency and the
                columns frequency, e', e'', u' and u''.
        """
        logger.info("Reading data from file %s.", self._txt_path)
        return np.loadtxt(self._txt_path, ndmin=2)

    def _download_prefix(self) -> str:
        """
        Prefix of the downloaded files, taken from the uploaded CSV name
        (e.g. "Sample 1.csv" -> "Sample_1"), so the user recognizes them.
        """
        name = Path(self._csv_file_name).name
        if name.lower().endswith(".csv"):
            name = name[: -len(".csv")]
        return secure_filename(name) or "sample"

    @abstractmethod
    def _download_stem(self) -> str:
        """
        Name, without extension, shared by the data file and the exported
        image (e.g. "Sample_1_rl_2.3_mm").
        """

    def image_file_name(self) -> str:
        """Name of the exported PNG image."""
        return f"{self._download_stem()}.png"

    def _file_title(self) -> str:
        """Title of the graphs, with the name of the uploaded file."""
        return _("File: %(name)s", name=self._csv_file_name)

    def _frequency_label(self) -> str:
        """Label of the x axis, with the file's frequency unit."""
        return _("Frequency (%(unit)s)", unit=self._frequency_unit)

    @staticmethod
    def _figure_to_png(fig: Figure, scale: float = 1.0) -> bytes:
        """
        Renders the figure as PNG in memory, without writing a file, at
        ``scale`` times the base resolution (1000 x 500 pixels).
        """
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=BASE_DPI * scale)
        return buffer.getvalue()

    @abstractmethod
    def generate_png(self, scale: float = 1.0) -> bytes:
        """
        Generates the PNG image of the graph for the analyzed sample.

        Args:
            scale: Resolution multiplier (1.5 for high-density screens),
                one of the values in ``IMAGE_SCALES``.

        Returns:
            bytes: PNG content, generated in memory.
        """

    @abstractmethod
    def generate_download(self) -> DownloadFile:
        """
        Generates the download file with the data shown in the graph.

        Returns:
            DownloadFile: Content, name and type of the file, in memory.
        """
