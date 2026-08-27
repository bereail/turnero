from rest_framework import serializers

from .models import Servicio, Turno


class ServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Servicio
        fields = ["id", "nombre", "descripcion", "duracion_minutos", "precio", "porcentaje_seña"]


class CrearTurnoSerializer(serializers.Serializer):
    servicio_id = serializers.IntegerField()
    inicio = serializers.DateTimeField()
    cliente_nombre = serializers.CharField(max_length=120)
    cliente_email = serializers.EmailField()
    cliente_telefono = serializers.CharField(max_length=30, required=False, allow_blank=True)


class TurnoSerializer(serializers.ModelSerializer):
    servicio = ServicioSerializer(read_only=True)

    class Meta:
        model = Turno
        fields = [
            "id", "servicio", "cliente_nombre", "cliente_email", "cliente_telefono",
            "inicio", "fin", "estado", "monto_seña",
        ]
        read_only_fields = fields
