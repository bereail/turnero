"""Cálculo del monto de seña a cobrar por un turno."""
from decimal import ROUND_HALF_UP, Decimal


def calcular_monto_seña(precio: Decimal, porcentaje_seña: int) -> Decimal:
    """Calcula el monto de la seña, redondeado a 2 decimales.

    `porcentaje_seña` es un entero 0-100. Si es 0, no se cobra seña
    (el turno se confirma directo, sin pasar por Mercado Pago).
    """
    if not (0 <= porcentaje_seña <= 100):
        raise ValueError("porcentaje_seña debe estar entre 0 y 100")

    monto = precio * Decimal(porcentaje_seña) / Decimal(100)
    return monto.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
