from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.db import transaction
from django.urls import reverse

from pacientes.models import Paciente
from .forms import RecetaForm, DetalleRecetaForm


@login_required
def nueva_receta(request, paciente_id):

    if request.user.rol != 'MEDICO':
        return HttpResponseForbidden('Acceso no autorizado.')

    paciente = get_object_or_404(
        Paciente,
        pk=paciente_id
    )

    if request.method == 'POST':

        receta_form = RecetaForm(request.POST)
        detalle_form = DetalleRecetaForm(request.POST)

        receta_valida = receta_form.is_valid()
        detalle_valido = detalle_form.is_valid()

        if receta_valida and detalle_valido:

            tipo = receta_form.cleaned_data['tipo_receta']
            cantidad = detalle_form.cleaned_data['cantidad_prescrita']
            limite = detalle_form.cleaned_data['limite_autorizado']

            if tipo == 'NORMAL':

                if cantidad is None:
                    detalle_form.add_error(
                        'cantidad_prescrita',
                        'Debe ingresar una cantidad para la receta normal.'
                    )

                if limite is not None:
                    detalle_form.add_error(
                        'limite_autorizado',
                        'Este campo corresponde a recetas diferidas.'
                    )

            elif tipo == 'DIFERIDA':

                if cantidad is not None:
                    detalle_form.add_error(
                        'cantidad_prescrita',
                        'La receta diferida no establece una cantidad definitiva.'
                    )

                if limite is None:
                    detalle_form.add_error(
                        'limite_autorizado',
                        'Debe establecer un límite máximo autorizado.'
                    )

            if not detalle_form.errors:

                with transaction.atomic():

                    receta = receta_form.save(commit=False)
                    receta.paciente = paciente
                    receta.medico = request.user
                    receta.estado = 'AUTORIZADA'
                    receta.save()

                    detalle = detalle_form.save(commit=False)
                    detalle.receta = receta
                    detalle.save()

                return redirect(
                    reverse('panel_medico')
                    + '?rut=' + paciente.rut
                    + '&registrada=1'
                )

    else:

        receta_form = RecetaForm()
        detalle_form = DetalleRecetaForm()

    contexto = {
        'paciente': paciente,
        'receta_form': receta_form,
        'detalle_form': detalle_form
    }

    return render(
        request,
        'medico/receta.html',
        contexto
    )