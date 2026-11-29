from django import forms
from django.utils import timezone

from prescripciones.models import Receta, DetalleReceta


class RecetaForm(forms.ModelForm):

    class Meta:
        model = Receta

        fields = [
            'tipo_receta',
            'fecha_inicio',
            'fecha_vencimiento'
        ]

        labels = {
            'tipo_receta': 'Tipo de receta',
            'fecha_inicio': 'Fecha de inicio',
            'fecha_vencimiento': 'Fecha de vencimiento'
        }

        widgets = {
            'tipo_receta': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'fecha_inicio': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            ),
            'fecha_vencimiento': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            )
        }

    def clean(self):

        datos = super().clean()

        inicio = datos.get('fecha_inicio')
        vencimiento = datos.get('fecha_vencimiento')

        if inicio and vencimiento:

            if vencimiento < inicio:
                self.add_error(
                    'fecha_vencimiento',
                    'El vencimiento no puede ser anterior al inicio.'
                )

        if vencimiento and vencimiento < timezone.localdate():

            self.add_error(
                'fecha_vencimiento',
                'No se puede emitir una receta vencida.'
            )

        return datos


class DetalleRecetaForm(forms.ModelForm):

    class Meta:
        model = DetalleReceta

        fields = [
            'medicamento',
            'unidades_por_dia',
            'cantidad_prescrita',
            'limite_autorizado'
        ]

        labels = {
            'medicamento': 'Medicamento de prueba',
            'unidades_por_dia': 'Unidades diarias simuladas',
            'cantidad_prescrita': 'Cantidad prescrita',
            'limite_autorizado': 'Límite máximo autorizado'
        }

        widgets = {
            'medicamento': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'unidades_por_dia': forms.NumberInput(
                attrs={'class': 'form-control'}
            ),
            'cantidad_prescrita': forms.NumberInput(
                attrs={'class': 'form-control'}
            ),
            'limite_autorizado': forms.NumberInput(
                attrs={'class': 'form-control'}
            )
        }