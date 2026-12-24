from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

from escola.models import Classe, Turma, Encarregado, Aluno, Matricula


@receiver(post_migrate)
def configurar_dados_iniciais(sender, **kwargs):
    if sender.name != 'escola':
        return
    for numero in range(1, 10):
        Classe.objects.get_or_create(numero=numero)

    # O grupo concede apenas permissões dos dados escolares. Nunca inclui Utilizador.
    grupo, _ = Group.objects.get_or_create(name='Gestores Escolares')
    modelos = (Classe, Turma, Encarregado, Aluno, Matricula)
    permissoes = Permission.objects.none()
    for modelo in modelos:
        content_type = ContentType.objects.get_for_model(modelo)
        permissoes = permissoes | Permission.objects.filter(content_type=content_type)
    grupo.permissions.set(permissoes)
