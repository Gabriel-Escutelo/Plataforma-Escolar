from django.db.models.signals import post_migrate
from django.dispatch import receiver

from escola.models import Classe


@receiver(post_migrate)
def criar_classes(sender, **kwargs):
    if sender.name == 'escola':
        for numero in range(1, 10):
            Classe.objects.get_or_create(numero=numero)
