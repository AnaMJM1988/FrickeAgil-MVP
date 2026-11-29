from django.db import transaction
from django.db.models import Sum
from django.core.exceptions import ValidationError
from django.utils import timezone

from pacientes.models import ControlMedico
from prescripciones.models import DetalleReceta
from prescripciones.services import calcular_cobertura
from .models import Dispensacion


def verificar_vigencia(receta):

    hoy = timezone.localdate()

    if receta.estado != 'AUTORIZADA':
        raise ValidationError('La receta no está autorizada.')

    if receta.fecha_vencimiento < hoy:
        raise ValidationError('La receta está vencida.')

    if receta.fecha_inicio > hoy:
        raise ValidationError('La receta aún no está vigente.')


def calcular_saldo(detalle):

    if detalle.receta.tipo_receta == 'DIFERIDA':
        limite = detalle.limite_autorizado
    else:
        limite = detalle.cantidad_prescrita

    if limite is None:
        raise ValidationError('No existe un límite autorizado.')

    entregado = detalle.dispensaciones.aggregate(
        total=Sum('cantidad_entregada')
    )['total'] or 0

    return max(0, limite - entregado)


@transaction.atomic
def registrar_dispensacion(detalle_id, funcionario, cantidad):

    if funcionario.rol != 'FARMACIA':
        raise ValidationError('Funcionario no autorizado.')

    detalle = DetalleReceta.objects.select_for_update().get(
        pk=detalle_id
    )

    receta = detalle.receta

    verificar_vigencia(receta)

    if receta.tipo_receta != 'NORMAL':
        raise ValidationError(
            'La receta diferida requiere evaluación adicional.'
        )

    saldo = calcular_saldo(detalle)

    if type(cantidad) is not int or cantidad <= 0:
        raise ValidationError(
            'La cantidad debe ser un entero positivo.'
        )

    if cantidad > saldo:
        raise ValidationError(
            'La cantidad supera el saldo autorizado.'
        )

    return Dispensacion.objects.create(
        detalle=detalle,
        funcionario=funcionario,
        cantidad_entregada=cantidad
    )


def evaluar_receta_diferida(detalle):

    receta = detalle.receta

    verificar_vigencia(receta)

    saldo = calcular_saldo(detalle)

    resultado = {
        'dias_brecha': None,
        'proximo_control': None,
        'fin_cobertura': None,
        'estado': 'Datos insuficientes'
    }

    proximo_control = ControlMedico.objects.filter(
        paciente=receta.paciente,
        estado='PROGRAMADO',
        fecha_control__gte=timezone.localdate()
    ).order_by('fecha_control').first()

    if not proximo_control:
        resultado['estado'] = 'Sin control programado'
        return resultado

    resultado['proximo_control'] = proximo_control.fecha_control

    coberturas = calcular_cobertura(
        receta.paciente,
        proximo_control
    )

    coincidencias = [
        cobertura
        for cobertura in coberturas
        if cobertura['medicamento'] == detalle.medicamento
    ]

    if len(coincidencias) != 1:
        resultado['estado'] = (
            'Antecedentes insuficientes o ambiguos. '
            'Requiere revisión médica.'
        )
        return resultado

    cobertura = coincidencias[0]

    resultado['fin_cobertura'] = cobertura['fin_cobertura']
    resultado['dias_brecha'] = cobertura['dias_brecha']

    if saldo == 0:
        resultado['estado'] = 'Autorización agotada'

    elif cobertura['dias_brecha'] is None:
        resultado['estado'] = 'Datos insuficientes'

    elif cobertura['dias_brecha'] == 0:
        resultado['estado'] = 'Sin brecha de cobertura'

    else:
        resultado['estado'] = (
            'Brecha detectada. Requiere validación médica.'
        )

    return resultado