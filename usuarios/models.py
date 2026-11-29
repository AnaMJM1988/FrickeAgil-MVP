from django.db import models
from django.contrib.auth.models import AbstractUser

# Modelo de usuario de FrickeÁgil
class Usuario(AbstractUser):

    class Rol(models.TextChoices):
        MEDICO = 'MEDICO', 'Médico'
        FARMACIA = 'FARMACIA', 'Funcionario de farmacia'

    rol = models.CharField(
        max_length=20,
        choices=Rol.choices
    )

    def __str__(self):
        return self.get_full_name() or self.username