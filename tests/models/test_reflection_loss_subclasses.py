import pytest

from src.models.dynamic_thickness_graph import DynamicThicknessGraph
from src.models.fixed_thickness_graph import FixedThicknessGraph
from src.models.variable_thickness_graph import VariableThicknessGraph


# Simulates the content of a real .txt file (mocked)
@pytest.fixture
def sample_txt(tmp_path):
    txt_path = tmp_path / "sample.txt"
    txt_content = (
        "8.0\t2.1\t0.3\t1.2\t0.2\n"
        "9.0\t2.3\t0.4\t1.3\t0.3\n"
        "10.0\t2.5\t0.5\t1.4\t0.4\n"
    )
    txt_path.write_text(txt_content)
    return str(txt_path)


# Classes derived from ReflectionLossGraph
@pytest.mark.parametrize(
    "graph_class,extra_args",
    [
        (FixedThicknessGraph, {"thickness": 2.5}),
        (
            DynamicThicknessGraph,
            {"thickness": 1.5, "slider_min": 1, "slider_max": 3},
        ),
        (VariableThicknessGraph, {"start": 1, "end": 3, "step": 0.5}),
    ],
)
class TestReflectionLossSubclasses:
    """Tests of the ReflectionLossGraph subclasses."""

    def test_generate_png(self, graph_class, extra_args, sample_txt):
        """Generates the graph in memory."""
        graph = graph_class(
            csv_file_name="test.csv",
            txt_path=sample_txt,
            frequency_unit="GHz",
            file_id="abc123",
            **extra_args,
        )
        assert graph.generate_png().startswith(b"\x89PNG")

    def test_generate_download(self, graph_class, extra_args, sample_txt):
        graph = graph_class(
            csv_file_name="test.csv",
            txt_path=sample_txt,
            frequency_unit="GHz",
            file_id="xyz789",
            **extra_args,
        )
        file = graph.generate_download()
        assert file.content
        assert file.name


def _variable_figure(sample_txt, start, end, step):
    graph = VariableThicknessGraph(
        csv_file_name="test.csv",
        txt_path=sample_txt,
        frequency_unit="GHz",
        file_id="colors",
        start=start,
        end=end,
        step=step,
    )
    fig = graph._create_curves_figure(
        graph._read_txt_data(), graph._thicknesses()
    )
    return fig.axes[0]


def test_up_to_ten_curves_uses_default_colors_and_legend(sample_txt):
    import matplotlib as mpl

    ax = _variable_figure(sample_txt, 1, 10, 1)
    default_colors = mpl.rcParams["axes.prop_cycle"].by_key()["color"]
    assert [line.get_color() for line in ax.get_lines()] == default_colors[:10]
    assert ax.get_legend()._ncols == 1


def test_more_than_ten_curves_uses_gradient_and_legend_columns(sample_txt):
    ax = _variable_figure(sample_txt, 1, 20, 1)
    colors = [tuple(line.get_color()) for line in ax.get_lines()]
    assert len(set(colors)) == 20
    assert ax.get_legend()._ncols == 2


@pytest.mark.parametrize(
    "csv_name, expected",
    [
        ("ferrocarbonila70.csv", "ferrocarbonila70_rl_2.5_mm.txt"),
        ("Sample 1 (final).csv", "Sample_1_final_rl_2.5_mm.txt"),
        ("../../etc.csv", "etc_rl_2.5_mm.txt"),
        (".csv", "sample_rl_2.5_mm.txt"),
    ],
)
def test_download_name_uses_the_csv_name(sample_txt, csv_name, expected):
    graph = FixedThicknessGraph(
        csv_file_name=csv_name,
        txt_path=sample_txt,
        frequency_unit="GHz",
        file_id="id",
        thickness=2.5,
    )
    assert graph.generate_download().name == expected
