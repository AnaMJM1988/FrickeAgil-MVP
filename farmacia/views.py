from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.core.exceptions import ValidationError
from django.urls import reverse
from urllib.parse import urlencode

from prescripciones.models import Receta
from .services import (
    verificar_vigencia,
    calcular_saldo,
    registrar_dispensacion,
    evaluar_receta_diferida
)


@login_required
def dispensar_receta(request, receta_id):

    if request.user.rol != 'FARMACIA':
        return HttpResponseForbidden('Acceso no autorizado.')

    receta = get_object_or_404(Receta, pk=receta_id)

    error = None
    detalles = []

    try:
        verificar_vigencia(receta)

        if request.method == 'POST':

            detalle = get_object_or_404(
                receta.detalles.all(),
                pk=request.POST.get('detalle')
            )

            cantidad = int(request.POST.get('cantidad', '0'))

            registrar_dispensacion(
                detalle.id,
                request.user,
                cantidad
            )

            parametros = urlencode({
                'rut': receta.paciente.rut,
                'dispensada': 1
            })

            return redirect(
                reverse('panel_farmacia') + '?' + parametros
            )

        for detalle in receta.detalles.all():

            item = {
                'detalle': detalle,
                'saldo': calcular_saldo(detalle),
                'evaluacion': None
            }

            if receta.tipo_receta == 'DIFERIDA':

                item['evaluacion'] = evaluar_receta_diferida(
                    detalle
                )

            detalles.append(item)

    except ValidationError as e:
        error = ' '.join(e.messages)

    except (ValueError, TypeError):
        error = 'Cantidad o identificador inválido.'

    contexto = {
        'receta': receta,
        'detalles': detalles,
        'error': error
    }

    return render(
        request,
        'farmacia/dispensacion.html',
        contexto
    )