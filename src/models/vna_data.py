"""
Reading and validation of the .csv file exported by the VNA (Vector Network
Analyzer).

The VNA software always produces the same structure: 15 header lines (with
the measurement metadata in fixed columns), 1601 measured points with the
columns ``frequency, e', e'', u', u''`` and a blank line at the end.
``VnaData.process`` validates this structure, extracts the metadata and
writes the .txt file (TAB-separated columns) used by the graphs.
"""

import csv
import logging
from dataclasses import dataclass

from flask_babel import gettext as _

from src.exceptions import InvalidVnaFileError
from src.utils.paths import generated_txt_path, uploaded_csv_path
from src.utils.units import FREQUENCY_FACTORS_HZ

logger = logging.getLogger(__name__)

# Fixed structure of the file exported by the VNA
HEADER_LINES = 15  # lines before the first measured point
COLUMNS_LINE_INDEX = 14  # "frequency(GHz),e',e'',u',u''"
LAST_POINT_INDEX = 1615  # 1601 measured points (lines 15 to 1615)
COLUMNS_PER_POINT = 5

# Recognized frequency bands: (code, start in GHz, end in GHz)
BANDS_GHZ = (
    ("X", 8.0, 12.4),
    ("Ku", 12.4, 18.0),
    ("K", 18.0, 26.0),
    ("Ka", 26.0, 40.0),
)


@dataclass(frozen=True)
class VnaMetadata:
    """Measurement information read from the file header and data."""

    cutoff_frequency: float
    frequency_unit: str
    sample_holder_length: float  # sample holder offset, in mm
    sample_distance: float  # mm
    sample_thickness: float  # mm
    ifbw: float  # Hz
    power: float  # dBm
    start_frequency: float  # in the file's unit
    end_frequency: float  # in the file's unit

    @property
    def band(self) -> str | None:
        """
        Code of the band that contains the whole measured range ("X", "Ku",
        "K" or "Ka"), or ``None`` if it is not recognized. The displayed
        name is translated on the page, in the chosen language.
        """
        ghz_factor = FREQUENCY_FACTORS_HZ[self.frequency_unit] / 1e9
        start_ghz = self.start_frequency * ghz_factor
        end_ghz = self.end_frequency * ghz_factor
        for code, band_start, band_end in BANDS_GHZ:
            if start_ghz >= band_start and end_ghz <= band_end:
                return code
        return None


def _valid_data_line(columns: list[str]) -> bool:
    """Whether the line has exactly the 5 expected numeric values."""
    if len(columns) != COLUMNS_PER_POINT:
        return False
    try:
        for value in columns:
            float(value)
    except ValueError:
        return False
    return True


class VnaData:
    """
    VNA file uploaded by the user, identified by a UUID.

    The CSV is read from ``csv_path`` and the result is written to
    ``txt_path`` (both in the data folder).
    """

    def __init__(self, file_id: str):
        """
        Args:
            file_id (str): Unique id of the upload.
        """
        self.file_id = file_id
        self.csv_path = str(uploaded_csv_path(file_id))
        self.txt_path = str(generated_txt_path(file_id))

    def process(self) -> VnaMetadata:
        """
        Reads the CSV only once, validates its structure, writes the data
        .txt and returns the measurement metadata.

        Raises:
            InvalidVnaFileError: If the file does not follow the VNA format.
                In that case the .txt is not written.
        """
        logger.info("Processing csv file %s.", self.csv_path)
        lines = self._read_lines()
        metadata = self._extract_metadata(lines)
        data_lines = self._extract_data_lines(lines)
        self._write_txt(data_lines)
        logger.info("Txt file written to %s.", self.txt_path)
        return metadata

    def _read_lines(self) -> list[str]:
        """Lines of the CSV, validating the count and the column header."""
        try:
            with open(self.csv_path, encoding="utf-8") as file:
                lines = file.readlines()
        except UnicodeDecodeError as error:
            raise InvalidVnaFileError(
                _("The file is not a valid CSV text file.")
            ) from error

        if len(lines) <= LAST_POINT_INDEX:
            raise InvalidVnaFileError(
                _(
                    "The file has %(lines)s lines; %(expected)s are expected.",
                    lines=len(lines),
                    expected=LAST_POINT_INDEX + 1,
                )
            )
        if not lines[COLUMNS_LINE_INDEX].lower().startswith("frequency("):
            raise InvalidVnaFileError(
                _(
                    "Header not recognized: line 15 should contain the "
                    "columns frequency, e', e'', u' and u''."
                )
            )
        return lines

    @staticmethod
    def _extract_metadata(lines: list[str]) -> VnaMetadata:
        """Reads the metadata from the fixed positions of the VNA header."""
        try:
            metadata = VnaMetadata(
                cutoff_frequency=float(lines[7][19:28]),
                frequency_unit=lines[7][28:31],
                # Sample holder length = sample offset
                sample_holder_length=float(lines[8][22:31]),
                sample_distance=float(lines[9][21:29]),
                sample_thickness=float(lines[10][19:27]),
                ifbw=float(lines[11][7:18]),
                power=float(lines[12][8:16]),
                start_frequency=float(lines[HEADER_LINES][:15]),
                end_frequency=float(lines[LAST_POINT_INDEX][0:15]),
            )
        except ValueError as error:
            raise InvalidVnaFileError(
                _("The information in the file header could not be read.")
            ) from error

        if metadata.frequency_unit not in FREQUENCY_FACTORS_HZ:
            raise InvalidVnaFileError(
                _(
                    "Frequency unit not recognized: %(unit)s.",
                    unit=repr(metadata.frequency_unit),
                )
            )
        return metadata

    @staticmethod
    def _extract_data_lines(lines: list[str]) -> list[list[str]]:
        """Columns of each measured point, validated."""
        # Skips the header and drops the final blank line that the VNA
        # always writes
        data_lines = list(csv.reader(lines[HEADER_LINES:]))[:-1]

        for line_number, columns in enumerate(
            data_lines, start=HEADER_LINES + 1
        ):
            if not _valid_data_line(columns):
                raise InvalidVnaFileError(
                    _(
                        "Line %(line)s of the file does not contain the "
                        "%(columns)s expected numeric values.",
                        line=line_number,
                        columns=COLUMNS_PER_POINT,
                    )
                )
        return data_lines

    def _write_txt(self, data_lines: list[list[str]]) -> None:
        """Writes one measured point per line, TAB-separated columns."""
        with open(self.txt_path, "w", encoding="utf-8") as file:
            for columns in data_lines:
                file.write("\t".join(columns).strip() + "\n")
