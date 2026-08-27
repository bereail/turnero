from datetime import date, datetime, time

from django.test import SimpleTestCase

from negocio.logic.disponibilidad import HorarioComercial, calcular_horarios_disponibles


class CalcularHorariosDisponiblesTests(SimpleTestCase):
    def setUp(self):
        self.dia = date(2026, 9, 1)  # martes
        self.horario = HorarioComercial(apertura=time(9, 0), cierre=time(11, 0), intervalo_minutos=30)

    def test_dia_vacio_devuelve_todos_los_horarios_posibles(self):
        horarios = calcular_horarios_disponibles(
            dia=self.dia, duracion_minutos=30, turnos_ocupados=[], horario=self.horario,
        )
        esperados = [
            datetime(2026, 9, 1, 9, 0),
            datetime(2026, 9, 1, 9, 30),
            datetime(2026, 9, 1, 10, 0),
            datetime(2026, 9, 1, 10, 30),
        ]
        self.assertEqual(horarios, esperados)

    def test_turno_ocupado_saca_los_horarios_que_se_superponen(self):
        ocupado = (datetime(2026, 9, 1, 9, 30), datetime(2026, 9, 1, 10, 0))
        horarios = calcular_horarios_disponibles(
            dia=self.dia, duracion_minutos=30, turnos_ocupados=[ocupado], horario=self.horario,
        )
        self.assertNotIn(datetime(2026, 9, 1, 9, 30), horarios)
        self.assertIn(datetime(2026, 9, 1, 9, 0), horarios)
        self.assertIn(datetime(2026, 9, 1, 10, 0), horarios)

    def test_turno_mas_largo_que_el_intervalo_bloquea_varios_horarios(self):
        # un turno de 9:00 a 10:00 (60min) debe bloquear el slot de 9:30 también,
        # aunque el slot de 9:30 en sí mismo no coincida exacto con el ocupado.
        ocupado = (datetime(2026, 9, 1, 9, 0), datetime(2026, 9, 1, 10, 0))
        horarios = calcular_horarios_disponibles(
            dia=self.dia, duracion_minutos=30, turnos_ocupados=[ocupado], horario=self.horario,
        )
        self.assertNotIn(datetime(2026, 9, 1, 9, 0), horarios)
        self.assertNotIn(datetime(2026, 9, 1, 9, 30), horarios)
        self.assertIn(datetime(2026, 9, 1, 10, 0), horarios)

    def test_turno_no_entra_si_se_pasa_del_horario_de_cierre(self):
        # servicio de 60 min, último slot posible sería 10:00 (cierra 11:00)
        horarios = calcular_horarios_disponibles(
            dia=self.dia, duracion_minutos=60, turnos_ocupados=[], horario=self.horario,
        )
        self.assertNotIn(datetime(2026, 9, 1, 10, 30), horarios)
        self.assertIn(datetime(2026, 9, 1, 10, 0), horarios)

    def test_no_ofrece_horarios_que_ya_pasaron_hoy(self):
        ahora = datetime(2026, 9, 1, 9, 45)
        horarios = calcular_horarios_disponibles(
            dia=self.dia, duracion_minutos=30, turnos_ocupados=[], horario=self.horario, ahora=ahora,
        )
        self.assertNotIn(datetime(2026, 9, 1, 9, 0), horarios)
        self.assertNotIn(datetime(2026, 9, 1, 9, 30), horarios)
        self.assertIn(datetime(2026, 9, 1, 10, 0), horarios)
