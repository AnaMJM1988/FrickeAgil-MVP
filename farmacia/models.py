from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from prescripciones.models import DetalleReceta


class Dispensacion(models.Model):
    detalle = models.ForeignKey(
        DetalleReceta,
        on_delete=models.PROTECT,
        related_name='dispensaciones'
    )

    funcionario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='dispensaciones_realizadas'
    )

    fecha_entrega = models.DateTimeField(auto_now_add=True)

    cantidad_entregada = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    def __str__(self):
        return f"Dispensación {self.id}"
