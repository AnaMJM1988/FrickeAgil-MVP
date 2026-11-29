from datetime import timedelta
from getpass import getpass

from django.utils import timezone
from django.db import transaction

from usuarios.models import Usuario
from pacientes.models import Paciente, ControlMedico
from prescripciones.models import Medicamento


def cargar_datos():
    password = getpass('Contraseña para las cuentas de prueba: ')

    if len(password) < 12:
        print('Utiliza al menos 12 caracteres.')
        return

    hoy = timezone.localdate()

    with transaction.atomic():

        # Usuario médico
        medico, creado = Usuario.objects.get_or_create(
            username='medico',
            defaults={
                'first_name': 'Daniel',
                'last_name': 'Demo',
                'rol': 'MEDICO'
            }
        )

        if creado:
            medico.set_password(password)
            medico.save()

        # Usuario farmacia
        farmacia, creado = Usuario.objects.get_or_create(
            username='farmacia',
            defaults={
                'first_name': 'Laura',
                'last_name': 'Demo',
                'rol': 'FARMACIA'
            }
        )

        if creado:
            farmacia.set_password(password)
            farmacia.save()

        # Pacientes ficticios
        paciente1, _ = Paciente.objects.get_or_create(
            rut='DEMO-001',
            defaults={
                'nombre': 'Paciente',
                'apellido': 'Demostración A'
            }
        )

        paciente2, _ = Paciente.objects.get_or_create(
            rut='DEMO-002',
            defaults={
                'nombre': 'Paciente',
                'apellido': 'Demostración B'
            }
        )

        # Próximos controles médicos
        ControlMedico.objects.get_or_create(
            paciente=paciente1,
            fecha_control=hoy + timedelta(days=40),
            defaults={'estado': 'PROGRAMADO'}
        )

        ControlMedico.objects.get_or_create(
            paciente=paciente2,
            fecha_control=hoy + timedelta(days=20),
            defaults={'estado': 'PROGRAMADO'}
        )

        # Medicamentos exclusivamente simulados
        Medicamento.objects.get_or_create(
            nombre='Medicamento de prueba A',
            concentracion='Simulada',
            unidad_medida='Unidad'
        )

        Medicamento.objects.get_or_create(
            nombre='Medicamento de prueba B',
            concentracion='Simulada',
            unidad_medida='Unidad'
        )

    print('Datos ficticios cargados correctamente.')


cargar_datos()