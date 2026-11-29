from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from django.db import transaction

from usuarios.models import Usuario
from pacientes.models import Paciente
from prescripciones.models import (
    Medicamento,
    Receta,
    DetalleReceta
)
from farmacia.models import Dispensacion


@transaction.atomic
def cargar_antecedentes():

    hoy = timezone.localdate()

    medico = Usuario.objects.get(username='medico')
    farmacia = Usuario.objects.get(username='farmacia')

    medicamento = Medicamento.objects.get(
        nombre='Medicamento de prueba A'
    )

    escenarios = [
        ('DEMO-001', 30),
        ('DEMO-002', 30),
    ]

    for rut, cantidad in escenarios:

        paciente = Paciente.objects.get(rut=rut)

        receta, _ = Receta.objects.get_or_create(
            paciente=paciente,
            medico=medico,
            fecha_inicio=hoy,
            tipo_receta='NORMAL',
            defaults={
                'fecha_vencimiento': hoy + timedelta(days=180),
                'estado': 'AUTORIZADA'
            }
        )

        detalle, _ = DetalleReceta.objects.get_or_create(
            receta=receta,
            medicamento=medicamento,
            defaults={
                'cantidad_prescrita': cantidad,
                'unidades_por_dia': Decimal('1.00')
            }
        )

        Dispensacion.objects.get_or_create(
            detalle=detalle,
            funcionario=farmacia,
            defaults={
                'cantidad_entregada': cantidad
            }
        )

        print(f'Antecedentes simulados creados: {rut}')

    print('Proceso finalizado correctamente.')


cargar_antecedentes()