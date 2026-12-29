"""
Regression test of the Reflection Loss (RL) calculation with the VNA example
file (2.3 mm sample, X band).

The reference values were obtained with the version of the calculation
validated in the undergraduate research project and must not change with
refactorings.
"""

import shutil

import pytest

from src.models.fixed_thickness_graph import FixedThicknessGraph
from src.models.vna_data import VnaData
from tests.conftest import EXAMPLE_CSV

# thickness (mm) -> {frequency (GHz): RL (dB)}
REFERENCE_VALUES = {
    1.0: {8.2: -0.03314, 10.3: -0.05183, 10.8276: -0.19287, 12.4: -0.0307},
    2.3: {8.2: -0.13891, 10.3: -0.27313, 10.8276: -0.78909, 12.4: -0.38404},
    4.0: {8.2: -0.69506, 10.3: -1.0082, 10.8276: -1.74965, 12.4: -0.78441},
}

# thickness (mm) -> (frequency of the minimum in GHz, minimum RL in dB)
REFERENCE_MINIMUMS = {
    1.0: (10.8276, -0.19287),
    2.3: (10.8276, -0.78909),
    4.0: (10.8276, -1.74965),
}


@pytest.fixture
def txt_path(monkeypatch, tmp_path):
    monkeypatch.setenv("DATA_FOLDER_PATH", str(tmp_path))
    shutil.copy(EXAMPLE_CSV, tmp_path / "ref.csv")

    vna_data = VnaData(file_id="ref")
    vna_data.process()
    return vna_data.txt_path


def _calculate(txt_path, thickness):
    graph = FixedThicknessGraph(
        csv_file_name="example.csv",
        txt_path=txt_path,
        frequency_unit="GHz",
        file_id="ref",
        thickness=thickness,
    )
    return graph._calculate_rl(graph._read_txt_data(), thickness)


@pytest.mark.parametrize("thickness", sorted(REFERENCE_VALUES))
def test_rl_at_reference_frequencies(txt_path, thickness):
    frequencies, rl = _calculate(txt_path, thickness)
    assert len(frequencies) == 1601

    for frequency, expected_rl in REFERENCE_VALUES[thickness].items():
        index = min(
            range(len(frequencies)),
            key=lambda i: abs(frequencies[i] - frequency),
        )
        assert frequencies[index] == pytest.approx(frequency)
        assert rl[index] == pytest.approx(expected_rl, abs=1e-5)


@pytest.mark.parametrize("thickness", sorted(REFERENCE_MINIMUMS))
def test_rl_minimum(txt_path, thickness):
    frequencies, rl = _calculate(txt_path, thickness)
    minimum_index = min(range(len(rl)), key=lambda i: rl[i])

    expected_frequency, expected_rl = REFERENCE_MINIMUMS[thickness]
    assert frequencies[minimum_index] == pytest.approx(expected_frequency)
    assert rl[minimum_index] == pytest.approx(expected_rl, abs=1e-5)
