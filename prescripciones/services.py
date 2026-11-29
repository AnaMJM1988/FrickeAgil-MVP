from datetime import timedelta

from django.utils import timezone

from prescripciones.models import DetalleReceta


def calcular_cobertura(paciente, proximo_control):

    resultados = []

    detalles = DetalleReceta.objects.filter(
        receta__paciente=paciente,
        receta__estado='AUTORIZADA',
        receta__tipo_receta='NORMAL'
    ).select_related('medicamento', 'receta')

    for detalle in detalles:

        entregas = list(detalle.dispensaciones.all())

        resultado = {
            'medicamento': detalle.medicamento,
            'fin_cobertura': None,
            'dias_brecha': None,
            'estado': 'Datos insuficientes'
        }

        if (
            len(entregas) == 1
            and detalle.unidades_por_dia > 0
        ):

            entrega = entregas[0]

            fecha_entrega = timezone.localtime(
                entrega.fecha_entrega
            ).date()

            dias_cobertura = int(
                entrega.cantidad_entregada
                / detalle.unidades_por_dia
            )

            fin_cobertura = fecha_entrega + timedelta(
                days=dias_cobertura - 1
            )

            resultado['fin_cobertura'] = fin_cobertura

            if proximo_control:

                dias_brecha = max(
                    0,
                    (
                        proximo_control.fecha_control
                        - fin_cobertura
                    ).days - 1
                )

                resultado['dias_brecha'] = dias_brecha

                if dias_brecha > 0:
                    resultado['estado'] = 'Existe brecha'
                else:
                    resultado['estado'] = 'Sin brecha'

            else:
                resultado['estado'] = 'Sin control programado'

        resultados.append(resultado)

    return resultados