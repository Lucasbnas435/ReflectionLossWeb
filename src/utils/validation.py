"""Validation of the numeric parameters entered by the user."""

import math
from collections.abc import Mapping
from typing import Any

from flask_babel import gettext as _

from src.exceptions import InvalidParameterError
from src.utils.thicknesses import count_thicknesses

MAX_THICKNESS_MM = 100.0
MAX_CURVES = 50


def read_number(
    source: Mapping[str, Any],
    name: str,
    label: str,
    default: float | None = None,
) -> float:
    """
    Converts the field ``name`` of ``source`` (e.g. ``request.args``) into a
    finite float. Accepts a decimal comma.

    Args:
        source: Values sent by the user.
        name: Field name.
        label: Field name shown in the error messages.
        default: Value used when the field is missing or empty; if ``None``,
            the field is required.

    Raises:
        InvalidParameterError: If the field is missing or not a finite
            number.
    """
    value = source.get(name)
    if value is None or str(value).strip() == "":
        if default is None:
            raise InvalidParameterError(
                _("Fill in the “%(field)s” field.", field=label)
            )
        return default
    try:
        number = float(str(value).replace(",", "."))
    except ValueError:
        raise InvalidParameterError(
            _("The “%(field)s” field must be a number.", field=label)
        ) from None
    if not math.isfinite(number):
        raise InvalidParameterError(
            _("The “%(field)s” field must be a finite number.", field=label)
        )
    return number


def validate_thickness(thickness: float, label: str) -> None:
    """Requires a thickness greater than 0 and at most ``MAX_THICKNESS_MM``."""
    if not 0 < thickness <= MAX_THICKNESS_MM:
        raise InvalidParameterError(
            _(
                "“%(field)s” must be greater than 0 and at most "
                "%(maximum)s mm.",
                field=label,
                maximum=format(MAX_THICKNESS_MM, "g"),
            )
        )


def validate_range(
    start: float, end: float, start_label: str, end_label: str
) -> None:
    """Requires two valid thicknesses, with ``start`` smaller than ``end``."""
    validate_thickness(start, start_label)
    validate_thickness(end, end_label)
    if start >= end:
        raise InvalidParameterError(
            _(
                "“%(start)s” must be smaller than “%(end)s”.",
                start=start_label,
                end=end_label,
            )
        )


def validate_variable_range(start: float, end: float, step: float) -> None:
    """
    Validates the range of the variable-thickness graph: valid range,
    positive step and at most ``MAX_CURVES`` curves.
    """
    validate_range(start, end, _("Start thickness"), _("End thickness"))
    if step <= 0:
        raise InvalidParameterError(_("“Step” must be greater than 0."))
    curve_count = count_thicknesses(start, end, step)
    if curve_count > MAX_CURVES:
        raise InvalidParameterError(
            _(
                "The chosen range produces %(curves)s curves; the maximum is "
                "%(maximum)s. Increase the step or narrow the range.",
                curves=curve_count,
                maximum=MAX_CURVES,
            )
        )
