from django.contrib import admin
from .models import Paciente, ControlMedico


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ('rut', 'nombre', 'apellido')
    search_fields = ('rut', 'nombre', 'apellido')


@admin.register(ControlMedico)
class ControlMedicoAdmin(admin.ModelAdmin):
    list_display = ('paciente', 'fecha_control', 'estado')
    list_filter = ('estado', 'fecha_control')
    search_fields = ('paciente__rut',)
