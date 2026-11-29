from datetime import timedelta
from django.utils import timezone
from django.db import transaction

from pacientes.models import Paciente, ControlMedico
from prescripciones.models import Receta, DetalleReceta
from farmacia.models import Dispensacion


@transaction.atomic
def cargar_escenario():

    origen = Paciente.objects.get(rut='DEMO-001')

    paciente, creado = Paciente.objects.get_or_create(
        rut='DEMO-003',
        defaults={
            'nombre': 'Paciente Demostración',
            'apellido': 'C'
        }
    )

    if not creado:
        print('DEMO-003 ya existe.')
        return

    hoy = timezone.localdate()

    ControlMedico.objects.create(
        paciente=paciente,
        fecha_control=hoy + timedelta(days=40),
        estado='PROGRAMADO'
    )

    for tipo in ['NORMAL', 'DIFERIDA']:

        anterior = DetalleReceta.objects.filter(
            receta__paciente=origen,
            receta__tipo_receta=tipo
        ).order_by('id').first()

        receta = Receta.objects.create(
            paciente=paciente,
            medico=anterior.receta.medico,
            fecha_inicio=hoy,
            fecha_vencimiento=hoy + timedelta(days=90),
            tipo_receta=tipo,
            estado='AUTORIZADA'
        )

        detalle = DetalleReceta.objects.create(
            receta=receta,
            medicamento=anterior.medicamento,
            unidades_por_dia=anterior.unidades_por_dia,
            cantidad_prescrita=anterior.cantidad_prescrita,
            limite_autorizado=anterior.limite_autorizado
        )

        if tipo == 'NORMAL':

            entrega = anterior.dispensaciones.first()

            Dispensacion.objects.create(
                detalle=detalle,
                funcionario=entrega.funcionario,
                cantidad_entregada=entrega.cantidad_entregada
            )

    print('Escenario DEMO-003 creado correctamente.')


cargar_escenario()