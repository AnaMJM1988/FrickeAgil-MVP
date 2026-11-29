from django.db import models


class Paciente(models.Model):

    rut = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


class ControlMedico(models.Model):

    class Estado(models.TextChoices):
        PROGRAMADO = 'PROGRAMADO', 'Programado'
        REALIZADO = 'REALIZADO', 'Realizado'
        CANCELADO = 'CANCELADO', 'Cancelado'

    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.PROTECT,
        related_name='controles'
    )

    fecha_control = models.DateField()

    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PROGRAMADO
    )

    def __str__(self):
        return f"{self.paciente} - {self.fecha_control}"