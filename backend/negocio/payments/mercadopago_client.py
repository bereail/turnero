"""Wrapper fino sobre el SDK de Mercado Pago.

Separado del resto del código para poder mockearlo fácil en los tests, y para
que si el día de mañana se cambia de pasarela de pago, el cambio quede acá.
"""
from dataclasses import dataclass
from decimal import Decimal

import mercadopago
from django.conf import settings


@dataclass(frozen=True)
class PreferenciaCreada:
    preference_id: str
    init_point: str


def _client() -> mercadopago.SDK:
    return mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)


def crear_preferencia(
    *,
    turno_id: str,
    titulo: str,
    monto: Decimal,
    email_comprador: str,
    back_url_success: str,
    back_url_failure: str,
) -> PreferenciaCreada:
    """Crea una preferencia de pago (Checkout Pro) para la seña de un turno.

    `turno_id` viaja como `external_reference`: es lo que el webhook usa
    para encontrar a qué Turno corresponde el pago cuando llega la notificación.
    """
    preference_data = {
        "items": [
            {
                "title": titulo,
                "quantity": 1,
                "unit_price": float(monto),
                "currency_id": "ARS",
            }
        ],
        "payer": {"email": email_comprador},
        "external_reference": str(turno_id),
        "back_urls": {
            "success": back_url_success,
            "failure": back_url_failure,
            "pending": back_url_failure,
        },
        "auto_return": "approved",
        "notification_url": settings.MERCADOPAGO_WEBHOOK_URL,
    }

    result = _client().preference().create(preference_data)
    response = result["response"]

    return PreferenciaCreada(
        preference_id=response["id"],
        init_point=response["init_point"],
    )


def obtener_pago(payment_id: str) -> dict:
    """Consulta un pago por su ID directo a la API de Mercado Pago.

    Deliberadamente NO confiamos en el cuerpo del webhook para saber si un pago
    fue aprobado — cualquiera podría mandarnos un POST fingiendo ser Mercado Pago.
    El webhook solo nos avisa "che, revisá el pago X"; la verdad la buscamos acá,
    con nuestro access token, directo a la API.
    """
    result = _client().payment().get(payment_id)
    return result["response"]
