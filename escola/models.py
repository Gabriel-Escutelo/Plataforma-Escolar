from django.db import models, transaction
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.core.exceptions import ValidationError


class Utilizador(AbstractUser):
    pass


class Classe(models.Model):
    numero = models.PositiveSmallIntegerField(
        unique=True,
        choices=[
            (1, '1.ª Classe'),
            (2, '2.ª Classe'),
            (3, '3.ª Classe'),
            (4, '4.ª Classe'),
            (5, '5.ª Classe'),
            (6, '6.ª Classe'),
            (7, '7.ª Classe'),
            (8, '8.ª Classe'),
            (9, '9.ª Classe'),
        ]
    )
    class Meta:
        ordering = ['numero']

    def __str__(self):
        return self.get_numero_display()


class Turma(models.Model):
    LETRAS = [
        ('A', 'Turma A'),
        ('B', 'Turma B'),
        ('C', 'Turma C'),
    ]

    classe = models.ForeignKey(
        Classe,
        on_delete=models.PROTECT,
        related_name='turmas'
    )

    nome = models.CharField(
        max_length=1,
        choices=LETRAS
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['classe', 'nome'],
                name='turma_unica_por_classe'
            )
        ]

    def __str__(self):
        return f'{self.classe} - {self.get_nome_display()}'


class Encarregado(models.Model):
    nome = models.CharField(max_length=150)
    bi = models.CharField(max_length=14, unique=True)
    telefone = models.CharField(max_length=20)
    morada = models.TextField()
    eliminado_em = models.DateTimeField(null=True, blank=True)
    eliminado_com_aluno = models.BooleanField(default=False)

    def __str__(self):
        return self.nome

    @transaction.atomic
    def eliminar(self):
        if self.eliminado_em is not None:
            return

        alunos = self.alunos.filter(
            eliminado_em__isnull=True
        )

        for aluno in alunos:
            outros_encarregados = aluno.encarregados.filter(
                eliminado_em__isnull=True
            ).exclude(pk=self.pk)

            if not outros_encarregados.exists():
                raise ValidationError(
                    f'Não é possível eliminar este encarregado. '
                    f'O aluno {aluno.nome} ficaria sem encarregado activo.'
                )

        self.eliminado_em = timezone.now()
        self.save(update_fields=['eliminado_em'])


class Aluno(models.Model):
    GENEROS = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
    ]

    nome = models.CharField(max_length=150)
    data_nascimento = models.DateField()
    genero = models.CharField(max_length=1, choices=GENEROS)
    telefone = models.CharField(max_length=20)
    morada = models.TextField()
    encarregados = models.ManyToManyField(
        Encarregado,
        related_name='alunos'
    )
    eliminado_em = models.DateTimeField(null=True, blank=True)

    @transaction.atomic
    def eliminar(self):
        if self.eliminado_em is not None:
            return

        agora = timezone.now()

        self.eliminado_em = agora
        self.save(update_fields=['eliminado_em'])

        for encarregado in self.encarregados.filter(
            eliminado_em__isnull=True
        ):
            outros_alunos = encarregado.alunos.filter(
                eliminado_em__isnull=True
            ).exclude(pk=self.pk)

            if not outros_alunos.exists():
                encarregado.eliminado_em = agora
                encarregado.eliminado_com_aluno = True

                encarregado.save(
                    update_fields=[
                        'eliminado_em',
                        'eliminado_com_aluno',
                    ]
                )

    def __str__(self):
        return self.nome


class Matricula(models.Model):
    aluno = models.OneToOneField(
        Aluno,
        on_delete=models.PROTECT,
        related_name='matricula'
    )

    turma = models.ForeignKey(
        Turma,
        on_delete=models.PROTECT,
        related_name='matriculas'
    )

    def __str__(self):
        return f'{self.aluno} - {self.turma}'

