import os
import shutil

import pytest

from src.exceptions import InvalidVnaFileError
from src.models.vna_data import VnaData, VnaMetadata
from tests.conftest import EXAMPLE_CSV


@pytest.fixture
def vna_data(monkeypatch, tmp_path):
    """VnaData with a copy of the example CSV in a temporary folder."""
    monkeypatch.setenv("DATA_FOLDER_PATH", str(tmp_path))
    shutil.copy(EXAMPLE_CSV, tmp_path / "example.csv")
    return VnaData(file_id="example")


def test_initial_properties(vna_data):
    assert vna_data.file_id == "example"
    assert os.path.basename(vna_data.csv_path) == "example.csv"
    assert os.path.basename(vna_data.txt_path) == "example.txt"


def test_process_returns_the_example_metadata(vna_data):
    metadata = vna_data.process()
    assert isinstance(metadata, VnaMetadata)
    assert metadata.cutoff_frequency == 6.56001
    assert metadata.frequency_unit == "GHz"
    assert metadata.sample_holder_length == 9.7
    assert metadata.sample_distance == 0.0
    assert metadata.sample_thickness == 2.3
    assert metadata.ifbw == 300.0
    assert metadata.power == 0.0
    assert metadata.start_frequency == 8.2
    assert metadata.end_frequency == 12.4
    assert metadata.band == "X"


def test_process_writes_txt_with_every_point(vna_data):
    vna_data.process()
    with open(vna_data.txt_path, encoding="utf-8") as f:
        lines = f.readlines()
    assert len(lines) == 1601
    assert lines[0].split("\t")[0] == "8.2000"
    assert lines[-1].startswith("12.4000")


@pytest.mark.parametrize(
    "start, end, unit, band",
    [
        (8.2, 12.4, "GHz", "X"),
        (12.4, 18.0, "GHz", "Ku"),
        (18.0, 26.0, "GHz", "K"),
        (18.0, 26.5, "GHz", None),
        (26.5, 40.0, "GHz", "Ka"),
        (8200.0, 12400.0, "MHz", "X"),
        (1.0, 2.0, "GHz", None),
    ],
)
def test_band(start, end, unit, band):
    metadata = VnaMetadata(
        cutoff_frequency=6.56,
        frequency_unit=unit,
        sample_holder_length=9.7,
        sample_distance=0.0,
        sample_thickness=2.3,
        ifbw=300.0,
        power=0.0,
        start_frequency=start,
        end_frequency=end,
    )
    assert metadata.band == band


@pytest.fixture
def vna_data_with_content(monkeypatch, tmp_path):
    """Creates a VnaData from arbitrary CSV content."""
    monkeypatch.setenv("DATA_FOLDER_PATH", str(tmp_path))

    def create(content: bytes) -> VnaData:
        (tmp_path / "test.csv").write_bytes(content)
        return VnaData(file_id="test")

    return create


def _example_content() -> bytes:
    with open(EXAMPLE_CSV, "rb") as f:
        return f.read()


@pytest.mark.parametrize(
    "content",
    [
        b"few,lines\n1,2\n",
        b"\xff\xfe\x00" * 10,
        _example_content().replace(b"frequency(GHz)", b"something else"),
        _example_content().replace(b"6.560010 GHz", b"abcdefgh GHz"),
        _example_content().replace(b"6.560010 GHz", b"6.560010 THz"),
    ],
    ids=[
        "few-lines",
        "not-utf8",
        "header",
        "header-value",
        "unit",
    ],
)
def test_invalid_file(vna_data_with_content, content):
    vna_data = vna_data_with_content(content)
    with pytest.raises(InvalidVnaFileError):
        vna_data.process()
    assert not os.path.exists(vna_data.txt_path)


def test_invalid_data_line(vna_data_with_content):
    content = _example_content().replace(b"8.2052", b"x.2052")
    vna_data = vna_data_with_content(content)
    with pytest.raises(InvalidVnaFileError, match="Line 18"):
        vna_data.process()
    # Nothing is written when the file is invalid
    assert not os.path.exists(vna_data.txt_path)


def _convert_to_mhz(content: bytes) -> bytes:
    """Same VNA file, with the cutoff and the frequencies in MHz."""
    text = content.decode("utf-8")
    # The VNA exports with CRLF, but Git may deliver the example with LF
    separator = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(separator)
    lines[7] = lines[7].replace("6.560010 GHz", "6560.010 MHz")
    for index in range(15, len(lines)):
        if lines[index].strip():
            columns = lines[index].split(",")
            columns[0] = f"{float(columns[0]) * 1000:15.4f}"
            lines[index] = ",".join(columns)
    return separator.join(lines).encode("utf-8")


def test_band_detected_with_frequencies_in_mhz(vna_data_with_content):
    vna_data = vna_data_with_content(_convert_to_mhz(_example_content()))
    metadata = vna_data.process()
    assert metadata.frequency_unit == "MHz"
    assert metadata.band == "X"


@pytest.mark.parametrize("separator", ["\r\n", "\n"], ids=["crlf", "lf"])
def test_line_ending_does_not_change_the_result(
    vna_data_with_content, separator
):
    """CSV with CRLF (as the VNA exports) or LF gives the same result."""
    # splitlines() keeps the final empty line; the separator closes the file
    lines = _example_content().decode("utf-8").splitlines()
    content = (separator.join(lines) + separator).encode("utf-8")
    vna_data = vna_data_with_content(content)
    metadata = vna_data.process()
    assert metadata.sample_thickness == 2.3
    assert metadata.band == "X"
    with open(vna_data.txt_path, encoding="utf-8") as file:
        txt_lines = file.readlines()
    assert len(txt_lines) == 1601
    assert txt_lines[-1].startswith("12.4000")
