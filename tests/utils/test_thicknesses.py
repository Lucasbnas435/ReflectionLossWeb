import pytest

from src.utils.thicknesses import count_thicknesses, generate_thicknesses


@pytest.mark.parametrize(
    "start, end, step, expected",
    [
        (1, 3, 1, [1.0, 2.0, 3.0]),
        (1, 2.5, 1, [1.0, 2.0, 2.5]),
        (0.1, 0.5, 0.1, [0.1, 0.2, 0.3, 0.4, 0.5]),
        (1, 2, 0.25, [1.0, 1.25, 1.5, 1.75, 2.0]),
        (2.3, 2.4, 1, [2.3, 2.4]),
        (1.5, 1.8, 0.3, [1.5, 1.8]),
    ],
)
def test_generate_thicknesses_includes_the_end(start, end, step, expected):
    assert generate_thicknesses(start, end, step) == expected
    assert count_thicknesses(start, end, step) == len(expected)


def test_count_in_a_large_range():
    assert count_thicknesses(0.1, 90, 0.01) == 8991


def test_thicknesses_are_float_even_with_integer_input():
    thicknesses = generate_thicknesses(1, 3, 1)
    assert all(isinstance(thickness, float) for thickness in thicknesses)
    assert [f"{thickness}mm" for thickness in thicknesses] == [
        "1.0mm",
        "2.0mm",
        "3.0mm",
    ]
