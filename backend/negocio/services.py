"""Capa de servicio: orquesta la lógica pura + la base de datos + Mercado Pago.

Las vistas (views/API) llaman acá. Acá no hay lógica de negocio de verdad —
eso vive en `logic/` y se testea aislado. Esto solo conecta las piezas.
"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .logic.disponibilidad import HorarioComercial, calcular_horarios_disponibles
from .logic.seña import calcular_monto_seña
from .models import Servicio, Turno
from .payments import mercadopago_client


def listar_horarios_disponibles(servicio: Servicio, dia: date) -> list[datetime]:
    turnos_del_dia = Turno.objects.filter(
        servicio=servicio,
        inicio__date=dia,
    )
    ocupados = [
        (t.inicio, t.fin) for t in turnos_del_dia if t.ocupa_turno
    ]

    return calcular_horarios_disponibles(
        dia=dia,
        duracion_minutos=servicio.duracion_minutos,
        turnos_ocupados=ocupados,
        horario=HorarioComercial(),
        ahora=timezone.now().replace(tzinfo=None) if dia == timezone.localdate() else None,
    )


@dataclass(frozen=True)
class TurnoCreado:
    turno: Turno
    link_pago: str | None


class HorarioNoDisponibleError(Exception):
    pass


@transaction.atomic
def crear_turno(
    *,
    servicio: Servicio,
    inicio: datetime,
    cliente_nombre: str,
    cliente_email: str,
    cliente_telefono: str,
    back_url_success: str,
    back_url_failure: str,
) -> TurnoCreado:
    """Crea el turno. Si el servicio pide seña, arranca el pago en Mercado Pago
    y el turno queda `pendiente_pago` hasta que el webhook confirme. Si no pide
    seña, el turno queda `confirmado` directo.
    """
    if timezone.is_aware(inicio):
        inicio = timezone.make_naive(inicio)
    
    fin = inicio + timedelta(minutes=servicio.duracion_minutos)

    disponibles = listar_horarios_disponibles(servicio, inicio.date())
    if inicio not in disponibles:
        raise HorarioNoDisponibleError("Ese horario ya no está disponible.")

    monto_seña = calcular_monto_seña(servicio.precio, servicio.porcentaje_seña)

    turno = Turno.objects.create(
        servicio=servicio,
        cliente_nombre=cliente_nombre,
        cliente_email=cliente_email,
        cliente_telefono=cliente_telefono,
        inicio=inicio,
        fin=fin,
        monto_seña=monto_seña,
        estado=Turno.Estado.PENDIENTE_PAGO if monto_seña > 0 else Turno.Estado.CONFIRMADO,
    )

    if monto_seña <= 0:
        return TurnoCreado(turno=turno, link_pago=None)

    preferencia = mercadopago_client.crear_preferencia(
        turno_id=str(turno.id),
        titulo=f"Seña — {servicio.nombre}",
        monto=monto_seña,
        email_comprador=cliente_email,
        back_url_success=back_url_success,
        back_url_failure=back_url_failure,
    )
    turno.mp_preference_id = preferencia.preference_id
    turno.save(update_fields=["mp_preference_id"])

    return TurnoCreado(turno=turno, link_pago=preferencia.init_point)


def confirmar_pago(payment_id: str) -> Turno | None:
    """Llamado desde el webhook: busca el pago real en Mercado Pago (nunca
    confiamos en lo que diga el POST del webhook) y, si está aprobado,
    confirma el turno correspondiente.
    """
    pago = mercadopago_client.obtener_pago(payment_id)

    turno_id = pago.get("external_reference")
    if not turno_id:
        return None

    try:
        turno = Turno.objects.get(id=turno_id)
    except Turno.DoesNotExist:
        return None

    turno.mp_payment_id = str(payment_id)

    if pago.get("status") == "approved":
        turno.estado = Turno.Estado.CONFIRMADO

    turno.save(update_fields=["mp_payment_id", "estado", "actualizado"])
    return turno
