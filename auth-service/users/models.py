from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Usuario de la farmacia.
    Roles posibles:
      - cliente: puede ver medicamentos (solo lectura)
      - quimico: puede crear/editar/eliminar medicamentos
    """
    ROLE_CHOICES = (
        ('cliente', 'Cliente'),
        ('quimico', 'Químico Farmacéutico'),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='cliente',
        help_text='Rol del usuario en el sistema de farmacia.'
    )
    phone = models.CharField(max_length=20, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.username} ({self.role})"

    @property
    def is_quimico(self):
        return self.role == 'quimico'

    @property
    def is_cliente(self):
        return self.role == 'cliente'