from django.urls import path

from . import api_views

urlpatterns = [
    path("servicios/", api_views.ServicioListView.as_view(), name="servicios-list"),
    path("servicios/<int:servicio_id>/horarios/", api_views.horarios_disponibles, name="horarios-disponibles"),
    path("turnos/", api_views.CrearTurnoView.as_view(), name="turnos-crear"),
    path("webhooks/mercadopago/", api_views.webhook_mercadopago, name="webhook-mercadopago"),
]
