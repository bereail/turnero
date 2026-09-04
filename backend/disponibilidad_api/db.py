"""Acceso a datos del servicio de disponibilidad.

Lee directo de la misma base Postgres que usa Django (solo lectura, nunca
escribe). No pasa por el ORM de Django a propósito: este proceso es async
(uvicorn) y el ORM de Django es sync — mezclarlos ahí es más problema que
solución. `negocio_servicio` y `negocio_turno` son nombres de tabla estables
(la convención de Django es `<app_label>_<modelo>`, y el app label "negocio"
no es algo que vaya a cambiar sin querer).
"""
import os
from datetime import date, datetime
from zoneinfo import ZoneInfo

import asyncpg

# Mismo huso horario que TIME_ZONE en backend/config/settings.py. Hardcodeado
# a propósito: si el negocio algún día no es de Argentina, este servicio va a
# necesitar bastante más que cambiar una constante.
TZ = ZoneInfo("America/Argentina/Buenos_Aires")

_pool: asyncpg.Pool | None = None


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            host=os.environ.get("POSTGRES_HOST", "localhost"),
            port=int(os.environ.get("POSTGRES_PORT", "5432")),
            database=os.environ.get("POSTGRES_DB", "turnero"),
            user=os.environ.get("POSTGRES_USER", "turnero"),
            password=os.environ.get("POSTGRES_PASSWORD", "turnero"),
            min_size=1,
            max_size=5,
        )
    return _pool


async def close_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


def ahora_local() -> datetime:
    return datetime.now(TZ).replace(tzinfo=None)


def hoy_local() -> date:
    return datetime.now(TZ).date()


def _naive_local(momento: datetime) -> datetime:
    return momento.astimezone(TZ).replace(tzinfo=None)


async def obtener_servicio_activo(servicio_id: int) -> dict | None:
    pool = await get_pool()
    row = await pool.fetchrow(
        "SELECT id, nombre, duracion_minutos FROM negocio_servicio WHERE id = $1 AND activo = true",
        servicio_id,
    )
    return dict(row) if row else None


async def turnos_ocupados_del_dia(servicio_id: int, dia: date) -> list[tuple[datetime, datetime]]:
    """Turnos que bloquean horario ese día — mismos estados que la property
    `Turno.ocupa_turno` del modelo Django (pendiente_pago, confirmado,
    completado; cancelado y ausente no bloquean).
    """
    pool = await get_pool()
    rows = await pool.fetch(
        """
        SELECT inicio, fin FROM negocio_turno
        WHERE servicio_id = $1
          AND (inicio AT TIME ZONE 'America/Argentina/Buenos_Aires')::date = $2
          AND estado IN ('pendiente_pago', 'confirmado', 'completado')
        """,
        # `inicio::date` a secas dependería del timezone de sesión de Postgres
        # (típicamente UTC) y daría el día equivocado para turnos de última
        # hora — mismo tipo de bug de timezone que services.py tuvo que
        # corregir del lado de Django.
        servicio_id,
        dia,
    )
    return [(_naive_local(r["inicio"]), _naive_local(r["fin"])) for r in rows]
