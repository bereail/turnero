from datetime import date

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import Servicio, Turno
from .serializers import CrearTurnoSerializer, ServicioSerializer, TurnoSerializer


class ServicioListView(APIView):
    def get(self, request):
        servicios = Servicio.objects.filter(activo=True)
        return Response(ServicioSerializer(servicios, many=True).data)


@api_view(["GET"])
def horarios_disponibles(request, servicio_id: int):
    try:
        servicio = Servicio.objects.get(id=servicio_id, activo=True)
    except Servicio.DoesNotExist:
        return Response({"error": "Servicio no encontrado."}, status=status.HTTP_404_NOT_FOUND)

    dia_str = request.query_params.get("dia")
    if not dia_str:
        return Response({"error": "Falta el parámetro 'dia' (YYYY-MM-DD)."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        dia = date.fromisoformat(dia_str)
    except ValueError:
        return Response({"error": "Formato de fecha inválido, usar YYYY-MM-DD."}, status=status.HTTP_400_BAD_REQUEST)

    horarios = services.listar_horarios_disponibles(servicio, dia)
    return Response({"horarios": [h.isoformat() for h in horarios]})


class CrearTurnoView(APIView):
    def post(self, request):
        entrada = CrearTurnoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        datos = entrada.validated_data

        try:
            servicio = Servicio.objects.get(id=datos["servicio_id"], activo=True)
        except Servicio.DoesNotExist:
            return Response({"error": "Servicio no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        try:
            resultado = services.crear_turno(
                servicio=servicio,
                inicio=datos["inicio"],
                cliente_nombre=datos["cliente_nombre"],
                cliente_email=datos["cliente_email"],
                cliente_telefono=datos.get("cliente_telefono", ""),
                back_url_success=request.build_absolute_uri("/turno-confirmado"),
                back_url_failure=request.build_absolute_uri("/turno-fallido"),
            )
        except services.HorarioNoDisponibleError as err:
            return Response({"error": str(err)}, status=status.HTTP_409_CONFLICT)

        return Response(
            {
                "turno": TurnoSerializer(resultado.turno).data,
                "link_pago": resultado.link_pago,
            },
            status=status.HTTP_201_CREATED,
        )


@api_view(["POST"])
def webhook_mercadopago(request):
    """Mercado Pago manda un POST acá cada vez que cambia el estado de un pago.
    El cuerpo trae solo el tipo y el ID — la confirmación real se busca en
    `services.confirmar_pago`, consultando la API de MP con nuestro access token.
    """
    tipo = request.data.get("type") or request.query_params.get("type")
    payment_id = (request.data.get("data") or {}).get("id") or request.query_params.get("data.id")

    if tipo != "payment" or not payment_id:
        return Response(status=status.HTTP_200_OK)

    services.confirmar_pago(payment_id)
    return Response(status=status.HTTP_200_OK)
