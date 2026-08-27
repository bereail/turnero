from django.contrib import admin

from .models import Servicio, Turno


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ["nombre", "duracion_minutos", "precio", "porcentaje_seña", "activo"]
    list_filter = ["activo"]
    search_fields = ["nombre"]


@admin.register(Turno)
class TurnoAdmin(admin.ModelAdmin):
    list_display = ["cliente_nombre", "servicio", "inicio", "estado", "monto_seña"]
    list_filter = ["estado", "servicio"]
    search_fields = ["cliente_nombre", "cliente_email"]
    date_hierarchy = "inicio"
    readonly_fields = ["id", "mp_preference_id", "mp_payment_id", "creado", "actualizado"]
