from django.contrib import admin
from .models import Medicamento, Receta, DetalleReceta


@admin.register(Medicamento)
class MedicamentoAdmin(admin.ModelAdmin):
    list_display = (
        'nombre', 'concentracion', 'unidad_medida'
    )
    search_fields = ('nombre',)


class DetalleRecetaInline(admin.TabularInline):
    model = DetalleReceta
    extra = 1


@admin.register(Receta)
class RecetaAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'paciente', 'medico',
        'tipo_receta', 'fecha_inicio',
        'fecha_vencimiento', 'estado'
    )

    list_filter = ('tipo_receta', 'estado')
    search_fields = ('paciente__rut',)
    inlines = [DetalleRecetaInline]


@admin.register(DetalleReceta)
class DetalleRecetaAdmin(admin.ModelAdmin):
    list_display = (
        'receta', 'medicamento',
        'cantidad_prescrita', 'unidades_por_dia'
    )