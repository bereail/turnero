"""Cálculo de horarios disponibles para reservar un turno.

Lógica pura: no toca la base de datos ni Django. Recibe los turnos ya ocupados
como una lista simple de tuplas (inicio, fin) para poder testearla aislada,
sin necesidad de una base de datos real — mismo enfoque que en METANUTRIC.
"""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta


@dataclass(frozen=True)
class HorarioComercial:
    apertura: time = time(9, 0)
    cierre: time = time(19, 0)
    intervalo_minutos: int = 30


def calcular_horarios_disponibles(
    dia: date,
    duracion_minutos: int,
    turnos_ocupados: list[tuple[datetime, datetime]],
    horario: HorarioComercial = HorarioComercial(),
    ahora: datetime | None = None,
) -> list[datetime]:
    """Devuelve los horarios de inicio disponibles para un turno de `duracion_minutos`
    en el día dado, evitando superposición con `turnos_ocupados` y horarios pasados.
    """
    duracion = timedelta(minutes=duracion_minutos)
    paso = timedelta(minutes=horario.intervalo_minutos)

    inicio_dia = datetime.combine(dia, horario.apertura)
    fin_dia = datetime.combine(dia, horario.cierre)

    disponibles: list[datetime] = []
    cursor = inicio_dia
    while cursor + duracion <= fin_dia:
        fin_propuesto = cursor + duracion

        si_es_pasado = ahora is not None and cursor < ahora
        se_superpone = any(
            cursor < fin_ocupado and fin_propuesto > inicio_ocupado
            for inicio_ocupado, fin_ocupado in turnos_ocupados
        )

        if not si_es_pasado and not se_superpone:
            disponibles.append(cursor)

        cursor += paso

    return disponibles
