from django.contrib import admin
from .models import Dispensacion


@admin.register(Dispensacion)
class DispensacionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'detalle', 'funcionario',
        'fecha_entrega', 'cantidad_entregada'
    )

    list_filter = ('fecha_entrega',)
    search_fields = (
        'detalle__receta__paciente__rut',
    )

    readonly_fields = ('fecha_entrega',)