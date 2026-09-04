from datetime import date, datetime
from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from disponibilidad_api import db
from disponibilidad_api.main import app


@pytest.fixture(autouse=True)
def _sin_pool_real():
    # La lifespan de la app abre un pool real de Postgres al arrancar — en
    # los tests no hay Postgres, así que se reemplaza por no-ops.
    with patch.object(db, "get_pool", AsyncMock(return_value=None)), patch.object(
        db, "close_pool", AsyncMock()
    ):
        yield


def _client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


@pytest.mark.asyncio
async def test_health():
    async with _client() as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_servicio_no_encontrado_devuelve_404():
    with patch.object(db, "obtener_servicio_activo", AsyncMock(return_value=None)):
        async with _client() as client:
            resp = await client.get("/servicios/999/horarios", params={"dia": "2026-09-10"})
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_dia_sin_turnos_devuelve_los_horarios_del_horario_comercial():
    servicio = {"id": 1, "nombre": "Corte", "duracion_minutos": 30}
    with patch.object(db, "obtener_servicio_activo", AsyncMock(return_value=servicio)), patch.object(
        db, "turnos_ocupados_del_dia", AsyncMock(return_value=[])
    ), patch.object(db, "hoy_local", lambda: date(2000, 1, 1)):
        async with _client() as client:
            resp = await client.get("/servicios/1/horarios", params={"dia": "2026-09-10"})

    assert resp.status_code == 200
    body = resp.json()
    assert body["servicio_id"] == 1
    assert body["servicio_nombre"] == "Corte"
    assert "2026-09-10T09:00:00" in body["horarios"]
    assert "2026-09-10T18:30:00" in body["horarios"]  # último turno de 30' antes de cerrar a las 19


@pytest.mark.asyncio
async def test_excluye_horarios_ya_ocupados():
    servicio = {"id": 1, "nombre": "Corte", "duracion_minutos": 30}
    ocupado = (datetime(2026, 9, 10, 9, 0), datetime(2026, 9, 10, 9, 30))
    with patch.object(db, "obtener_servicio_activo", AsyncMock(return_value=servicio)), patch.object(
        db, "turnos_ocupados_del_dia", AsyncMock(return_value=[ocupado])
    ), patch.object(db, "hoy_local", lambda: date(2000, 1, 1)):
        async with _client() as client:
            resp = await client.get("/servicios/1/horarios", params={"dia": "2026-09-10"})

    horarios = resp.json()["horarios"]
    assert "2026-09-10T09:00:00" not in horarios
    assert "2026-09-10T09:30:00" in horarios
