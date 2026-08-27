import uuid

from django.db import models


class Servicio(models.Model):
    """Un servicio que ofrece el negocio (ej: 'Corte de pelo', 'Service de auto')."""

    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    duracion_minutos = models.PositiveIntegerField(help_text="Duración del turno en minutos")
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    porcentaje_seña = models.PositiveIntegerField(
        default=30,
        help_text="Porcentaje del precio que se cobra como seña al reservar (0-100)",
    )
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Turno(models.Model):
    """Una reserva de un cliente para un servicio, en una fecha/hora."""

    class Estado(models.TextChoices):
        PENDIENTE_PAGO = "pendiente_pago", "Pendiente de pago"
        CONFIRMADO = "confirmado", "Confirmado"
        CANCELADO = "cancelado", "Cancelado"
        COMPLETADO = "completado", "Completado"
        AUSENTE = "ausente", "El cliente no vino"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    servicio = models.ForeignKey(Servicio, on_delete=models.PROTECT, related_name="turnos")

    cliente_nombre = models.CharField(max_length=120)
    cliente_email = models.EmailField()
    cliente_telefono = models.CharField(max_length=30, blank=True)

    inicio = models.DateTimeField()
    fin = models.DateTimeField()

    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE_PAGO)

    monto_seña = models.DecimalField(max_digits=10, decimal_places=2)
    mp_preference_id = models.CharField(max_length=120, blank=True)
    mp_payment_id = models.CharField(max_length=120, blank=True)

    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["inicio"]
        indexes = [models.Index(fields=["inicio", "fin"])]

    def __str__(self):
        return f"{self.servicio.nombre} — {self.cliente_nombre} ({self.inicio:%d/%m %H:%M})"

    @property
    def ocupa_turno(self) -> bool:
        """Si este turno bloquea el horario (no está cancelado ni vencido sin pagar)."""
        return self.estado in (Turno.Estado.PENDIENTE_PAGO, Turno.Estado.CONFIRMADO, Turno.Estado.COMPLETADO)
