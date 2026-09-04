from datetime import date

from pydantic import BaseModel, Field


class DisponibilidadResponse(BaseModel):
    servicio_id: int
    servicio_nombre: str
    dia: date
    horarios: list[str] = Field(
        description="Horarios de inicio disponibles, ISO 8601 en hora local (America/Argentina/Buenos_Aires)."
    )
