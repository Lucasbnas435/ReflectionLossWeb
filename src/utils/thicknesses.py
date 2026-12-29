import math

# Tolerance for floating-point errors when comparing thicknesses (in mm)
TOLERANCE_MM = 1e-9


def generate_thicknesses(start: float, end: float, step: float) -> list[float]:
    """
    Thicknesses (mm) from ``start`` to ``end``, included, every ``step``.

    If ``end`` does not fall exactly on the sequence, it is added as the
    last thickness, so the chosen end thickness is always plotted.
    E.g. (1, 3, 1) -> [1.0, 2.0, 3.0]; (1, 2.5, 1) -> [1.0, 2.0, 2.5].
    """
    step_count = math.floor((end - start) / step + TOLERANCE_MM)
    thicknesses = [
        float(round(start + index * step, 3))
        for index in range(step_count + 1)
    ]
    rounded_end = float(round(end, 3))
    if thicknesses[-1] < rounded_end - TOLERANCE_MM:
        thicknesses.append(rounded_end)
    return thicknesses


def count_thicknesses(start: float, end: float, step: float) -> int:
    """Number of generated thicknesses, without building the list."""
    count = math.floor((end - start) / step + TOLERANCE_MM) + 1
    last = round(start + (count - 1) * step, 3)
    return count + (1 if last < round(end, 3) - TOLERANCE_MM else 0)
