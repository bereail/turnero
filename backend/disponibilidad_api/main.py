"""Servicio de solo lectura: horarios disponibles para reservar un turno.

Vive separado del monolito Django a propósito. Es el endpoint con más lecturas
concurrentes de todo el sistema — cada visitante de la página de reserva lo
consulta al menos una vez antes de elegir horario, y puede volver a
consultarlo varias veces cambiando de día en el calendario — así que se
beneficia de I/O async real (una consulta a Postgres por request, sin
bloquear un worker entero como en un WSGI sync). Django/DRF sigue siendo dueño
de todo lo que escribe (crear turno, webhook de pago): ahí la consistencia
importa más que la latencia.

Reusa la misma lógica pura de negocio.logic.disponibilidad que ya usa Django
y que ya está testeada (backend/negocio/tests/test_disponibilidad.py) — este
servicio no reimplementa la regla de negocio, solo le da una entrada de datos
y una interfaz distintas.
"""
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query

from negocio.logic.disponibilidad import HorarioComercial, calcular_horarios_disponibles

from . import db
from .schemas import DisponibilidadResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.get_pool()
    yield
    await db.close_pool()


app = FastAPI(
    title="Turnero — Disponibilidad",
    description="Consulta de horarios disponibles, servicio async separado del backend Django.",
    version="1.0.0",
    lifespan=lifespan,
)


async def servicio_activo(servicio_id: int) -> dict:
    servicio = await db.obtener_servicio_activo(servicio_id)
    if servicio is None:
        raise HTTPException(status_code=404, detail="Servicio no encontrado.")
    return servicio


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/servicios/{servicio_id}/horarios", response_model=DisponibilidadResponse)
async def horarios_disponibles(
    dia: Annotated[date, Query(description="YYYY-MM-DD")],
    servicio: Annotated[dict, Depends(servicio_activo)],
) -> DisponibilidadResponse:
    ocupados = await db.turnos_ocupados_del_dia(servicio["id"], dia)
    ahora = db.ahora_local() if dia == db.hoy_local() else None

    horarios = calcular_horarios_disponibles(
        dia=dia,
        duracion_minutos=servicio["duracion_minutos"],
        turnos_ocupados=ocupados,
        horario=HorarioComercial(),
        ahora=ahora,
    )

    return DisponibilidadResponse(
        servicio_id=servicio["id"],
        servicio_nombre=servicio["nombre"],
        dia=dia,
        horarios=[h.isoformat() for h in horarios],
    )
