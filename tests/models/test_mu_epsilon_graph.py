import pytest

from src.models.mu_epsilon_graph import MuEpsilonGraph


@pytest.fixture
def sample_txt(tmp_path):
    """Creates a .txt file with simulated frequency, epsilon and mu data."""
    txt_path = tmp_path / "sample.txt"
    txt_content = (
        "8.0\t2.1\t0.3\t1.2\t0.2\n"
        "9.0\t2.3\t0.4\t1.3\t0.3\n"
        "10.0\t2.5\t0.5\t1.4\t0.4\n"
    )
    txt_path.write_text(txt_content)
    return str(txt_path)


def test_read_txt_data(sample_txt):
    """Reads the data of the txt file."""
    graph = MuEpsilonGraph(
        csv_file_name="test.csv",
        txt_path=sample_txt,
        frequency_unit="GHz",
        file_id="123",
    )
    data = graph._read_txt_data()
    assert data.shape == (3, 5)
    assert data[0, 1] == 2.1  # e'
    assert data[-1, 4] == 0.4  # u''


def test_generate_png(sample_txt):
    """Generates the graph in memory."""
    graph = MuEpsilonGraph(
        csv_file_name="test.csv",
        txt_path=sample_txt,
        frequency_unit="GHz",
        file_id="abc123",
    )
    assert graph.generate_png().startswith(b"\x89PNG")


def test_generate_download(sample_txt):
    graph = MuEpsilonGraph(
        csv_file_name="test.csv",
        txt_path=sample_txt,
        frequency_unit="GHz",
        file_id="xyz789",
    )
    file = graph.generate_download()
    assert file.name == "test_mu_epsilon.txt"
    content = file.content.decode("utf-8")
    lines = [line.split("\t") for line in content.splitlines()]
    assert [cell.strip() for cell in lines[0]] == [
        "Frequency(GHz)",
        "e'",
        "e''",
        "mu'",
        "mu''",
    ]
    assert [cell.strip() for cell in lines[1]] == [
        "8.0",
        "2.1",
        "0.3",
        "1.2",
        "0.2",
    ]
