FATORES_FREQUENCIA_HZ = {
    "Hz": 1.0,
    "kHz": 1e3,
    "MHz": 1e6,
    "GHz": 1e9,
}


def fator_frequencia_hz(unidade_frequencia: str) -> float:
    """Fator para converter a unidade de frequência do VNA em Hz."""
    try:
        return FATORES_FREQUENCIA_HZ[unidade_frequencia.strip()]
    except KeyError:
        raise ValueError(
            f"Unidade de frequência não suportada: {unidade_frequencia!r}"
        ) from None
