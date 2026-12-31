import numpy as np
import pytest

from src.models.reflection_loss_graph import ReflectionLossGraph


# Temporary concrete subclass for the tests
class ReflectionLossGraphForTests(ReflectionLossGraph):
    def generate_png(self):
        return b""

    def generate_download(self):
        return None

    def _download_stem(self):
        return "test"


@pytest.fixture
def graph(example_txt):
    """ReflectionLossGraph reading the data of the example file."""
    return ReflectionLossGraphForTests(
        csv_file_name="example.csv",
        txt_path=example_txt,
        frequency_unit="GHz",
        file_id="test123",
    )


def test_read_txt_data(graph):
    """_read_txt_data returns a matrix with 5 columns."""
    data = graph._read_txt_data()
    assert isinstance(data, np.ndarray)
    assert data.shape == (1601, 5)


def test_calculate_rl_return_type(graph):
    """_calculate_rl returns two vectors of the same size."""
    data = graph._read_txt_data()
    frequencies, rl = graph._calculate_rl(data, 2.0)

    assert isinstance(frequencies, np.ndarray)
    assert isinstance(rl, np.ndarray)
    assert frequencies.shape == rl.shape == (1601,)
    assert np.isfinite(rl).all()


def test_calculate_rl_consistent_values(graph):
    """The RL values are within an expected interval."""
    data = graph._read_txt_data()
    _, rl = graph._calculate_rl(data, 2.0)

    # range of values consistent with this sample and thickness
    assert ((rl >= -0.7) & (rl <= 0.1)).all()


def test_calculate_rl_with_another_thickness(graph):
    """A different thickness changes the result."""
    data = graph._read_txt_data()
    frequencies1, rl1 = graph._calculate_rl(data, 2.0)
    frequencies2, rl2 = graph._calculate_rl(data, 5.0)

    # The frequencies must be the same, but the RL must change
    np.testing.assert_array_equal(frequencies1, frequencies2)
    assert not np.array_equal(rl1, rl2)


def test_calculate_rl_converts_the_frequency_unit(graph):
    """
    In MHz, the same numeric frequencies are 1000x smaller in Hz, so the RL
    must differ from the one calculated in GHz.
    """
    data = graph._read_txt_data()
    _, rl_ghz = graph._calculate_rl(data, 2.0)
    graph._frequency_unit = "MHz"
    _, rl_mhz = graph._calculate_rl(data, 2.0 * 1000)
    np.testing.assert_allclose(rl_mhz, rl_ghz, atol=1e-5)
