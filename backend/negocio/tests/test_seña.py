from decimal import Decimal

from django.test import SimpleTestCase

from negocio.logic.seña import calcular_monto_seña


class CalcularMontoSeñaTests(SimpleTestCase):
    def test_calcula_el_porcentaje_correctamente(self):
        self.assertEqual(calcular_monto_seña(Decimal("1000.00"), 30), Decimal("300.00"))

    def test_redondea_a_dos_decimales(self):
        self.assertEqual(calcular_monto_seña(Decimal("1000.00"), 33), Decimal("330.00"))
        self.assertEqual(calcular_monto_seña(Decimal("100.00"), 33), Decimal("33.00"))

    def test_cero_por_ciento_da_seña_cero(self):
        self.assertEqual(calcular_monto_seña(Decimal("1000.00"), 0), Decimal("0.00"))

    def test_cien_por_ciento_da_el_precio_completo(self):
        self.assertEqual(calcular_monto_seña(Decimal("1000.00"), 100), Decimal("1000.00"))

    def test_porcentaje_invalido_lanza_error(self):
        with self.assertRaises(ValueError):
            calcular_monto_seña(Decimal("1000.00"), 150)
        with self.assertRaises(ValueError):
            calcular_monto_seña(Decimal("1000.00"), -10)
