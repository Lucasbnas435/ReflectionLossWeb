import numpy as np
import pytest

from src.utils.text_table import format_table

HEADER = ["Frequency(GHz)", "RL(dB)", "10.25mm"]
ROWS = [["8.200000", "-0.138910", "-1.5"], ["12.400000", "-12.384040", "0.1"]]


@pytest.mark.parametrize("tab_size", [2, 4, 8])
def test_columns_line_up_with_any_tab_size(tab_size):
    lines = format_table(HEADER, ROWS).splitlines()
    expanded = [line.expandtabs(tab_size) for line in lines]
    # Right-aligned columns: every cell ends at the same position
    for column in range(len(HEADER)):
        ends = set()
        for line in lines:
            cells = line.split("\t")
            before = "\t".join(cells[: column + 1])
            ends.add(len(before.expandtabs(tab_size)))
        assert len(ends) == 1
    assert len({len(line) for line in expanded}) == 1


def test_cells_are_separated_by_tab_and_readable_by_numpy():
    text = format_table(HEADER, ROWS)
    assert text.endswith("\n")
    assert all(line.count("\t") == 2 for line in text.splitlines())
    data = np.loadtxt(text.splitlines(), skiprows=1)
    np.testing.assert_allclose(data[1], [12.4, -12.38404, 0.1])


def test_long_cells_widen_the_columns():
    lines = format_table(["F"], [["1234567890123456"]]).splitlines()
    assert lines[1] == "1234567890123456".rjust(23)
