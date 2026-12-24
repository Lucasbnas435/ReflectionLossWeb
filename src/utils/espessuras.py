import math

# Tolerância para erros de ponto flutuante ao comparar espessuras (em mm)
TOLERANCIA_MM = 1e-9


def gerar_espessuras(inicio: float, fim: float, passo: float) -> list[float]:
    """
    Espessuras (mm) de ``inicio`` até ``fim``, inclusive, variando ``passo``.

    Se ``fim`` não cair exatamente na sequência, ele é acrescentado como
    última espessura, para que a espessura final escolhida sempre seja
    plotada. Ex.: (1, 3, 1) -> [1.0, 2.0, 3.0]; (1, 2.5, 1) -> [1.0, 2.0, 2.5].
    """
    quantidade_passos = math.floor((fim - inicio) / passo + TOLERANCIA_MM)
    espessuras = [
        float(round(inicio + indice * passo, 3))
        for indice in range(quantidade_passos + 1)
    ]
    fim_arredondado = float(round(fim, 3))
    if espessuras[-1] < fim_arredondado - TOLERANCIA_MM:
        espessuras.append(fim_arredondado)
    return espessuras


def quantidade_espessuras(inicio: float, fim: float, passo: float) -> int:
    """Quantidade de espessuras geradas, sem montar a lista."""
    quantidade = math.floor((fim - inicio) / passo + TOLERANCIA_MM) + 1
    ultima = round(inicio + (quantidade - 1) * passo, 3)
    return quantidade + (1 if ultima < round(fim, 3) - TOLERANCIA_MM else 0)
