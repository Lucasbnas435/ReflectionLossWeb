FREQUENCY_FACTORS_HZ = {
    "Hz": 1.0,
    "kHz": 1e3,
    "MHz": 1e6,
    "GHz": 1e9,
}


def frequency_factor_hz(frequency_unit: str) -> float:
    """Factor that converts the VNA frequency unit to Hz."""
    try:
        return FREQUENCY_FACTORS_HZ[frequency_unit.strip()]
    except KeyError:
        raise ValueError(
            f"Unsupported frequency unit: {frequency_unit!r}"
        ) from None
