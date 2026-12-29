import pytest

from src.exceptions import InvalidParameterError
from src.utils.validation import (
    read_number,
    validate_range,
    validate_thickness,
    validate_variable_range,
)


@pytest.mark.parametrize(
    "value, expected", [("1.5", 1.5), ("1,5", 1.5), (" 2 ", 2.0), (3, 3.0)]
)
def test_read_valid_number(value, expected):
    assert read_number({"x": value}, "x", "X") == expected


def test_read_number_uses_default_when_missing():
    assert read_number({}, "x", "X", default=4.0) == 4.0


@pytest.mark.parametrize("value", ["", "abc", "nan", "inf", None])
def test_read_invalid_number(value):
    with pytest.raises(InvalidParameterError):
        read_number({"x": value}, "x", "X")


@pytest.mark.parametrize("thickness", [0, -1, 100.1])
def test_thickness_out_of_bounds(thickness):
    with pytest.raises(InvalidParameterError):
        validate_thickness(thickness, "Thickness")


def test_range_with_start_greater_than_end():
    with pytest.raises(InvalidParameterError):
        validate_range(3, 1, "Start", "End")


@pytest.mark.parametrize(
    "start, end, step", [(1, 3, 0), (1, 3, -1), (0.1, 90, 0.01)]
)
def test_invalid_variable_range(start, end, step):
    with pytest.raises(InvalidParameterError):
        validate_variable_range(start, end, step)


def test_valid_variable_range():
    validate_variable_range(1, 10, 0.5)
