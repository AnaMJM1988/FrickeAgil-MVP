from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden
from pacientes.models import Paciente, ControlMedico
from django.utils import timezone
from prescripciones.services import calcular_cobertura
from prescripciones.models import Receta
@login_required
def inicio(request):
    if request.user.rol == 'MEDICO':
        return redirect('panel_medico')

    if request.user.rol == 'FARMACIA':
        return redirect('panel_farmacia')

    if request.user.is_superuser:
        return redirect('admin:index')

    return HttpResponseForbidden('Usuario sin rol autorizado.')


@login_required
def panel_medico(request):

    if request.user.rol != 'MEDICO':
        return HttpResponseForbidden('Acceso no autorizado.')

    rut = request.GET.get('rut', '').strip().upper()

    paciente = None
    proximo_control = None
    error = None
    coberturas = []

    if rut:

        paciente = Paciente.objects.filter(
            rut__iexact=rut
        ).first()

        if paciente:

            proximo_control = ControlMedico.objects.filter(
                paciente=paciente,
                estado='PROGRAMADO',
                fecha_control__gte=timezone.localdate()
            ).order_by('fecha_control').first()

            coberturas = calcular_cobertura(
                paciente,
                proximo_control
            )

        else:
            error = 'No se encontró un paciente con ese identificador.'

    contexto = {
        'rut': rut,
        'paciente': paciente,
        'proximo_control': proximo_control,
        'error': error,
        'coberturas': coberturas
    }

    return render(request, 'medico/panel.html', contexto)

@login_required
def panel_farmacia(request):

    if request.user.rol != 'FARMACIA':
        return HttpResponseForbidden('Acceso no autorizado.')

    rut = request.GET.get('rut', '').strip().upper()

    paciente = None
    recetas = []
    error = None

    if rut:
        paciente = Paciente.objects.filter(
            rut__iexact=rut
        ).first()

        if paciente:
            recetas = Receta.objects.filter(
                paciente=paciente
            ).order_by('-fecha_emision', '-id')

        else:
            error = 'No se encontró al paciente.'

    contexto = {
        'rut': rut,
        'paciente': paciente,
        'recetas': recetas,
        'error': error,
        'hoy': timezone.localdate()
    }

    return render(
        request,
        'farmacia/panel.html',
        contexto
    )