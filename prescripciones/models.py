from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from pacientes.models import Paciente
from decimal import Decimal

class Medicamento(models.Model):

    nombre = models.CharField(max_length=150)
    concentracion = models.CharField(max_length=50)
    unidad_medida = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.nombre} {self.concentracion}"


class Receta(models.Model):

    class Tipo(models.TextChoices):
        NORMAL = 'NORMAL', 'Normal'
        DIFERIDA = 'DIFERIDA', 'Diferida'

    class Estado(models.TextChoices):
        AUTORIZADA = 'AUTORIZADA', 'Autorizada'
        FINALIZADA = 'FINALIZADA', 'Finalizada'
        CANCELADA = 'CANCELADA', 'Cancelada'

    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.PROTECT,
        related_name='recetas'
    )

    medico = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='recetas_emitidas'
    )

    fecha_emision = models.DateField(auto_now_add=True)
    fecha_inicio = models.DateField()
    fecha_vencimiento = models.DateField()

    tipo_receta = models.CharField(
        max_length=20,
        choices=Tipo.choices
    )

    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.AUTORIZADA
    )

    def __str__(self):
        return f"Receta {self.id} - {self.paciente}"


class DetalleReceta(models.Model):

    receta = models.ForeignKey(
        Receta,
        on_delete=models.PROTECT,
        related_name='detalles'
    )

    medicamento = models.ForeignKey(
        Medicamento,
        on_delete=models.PROTECT
    )

    cantidad_prescrita = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    unidades_por_dia = models.DecimalField(
    max_digits=8,
    decimal_places=2,
    validators=[MinValueValidator(Decimal('0.01'))]
    
)
    
    limite_autorizado = models.PositiveIntegerField(
            null=True,
            blank=True,
            validators=[MinValueValidator(1)]
    )
    def __str__(self):
        return f"{self.receta} - {self.medicamento}"