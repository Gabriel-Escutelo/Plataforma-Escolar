from datetime import date
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from escola.models import (
    Aluno,
    Classe,
    Turma,
    Encarregado,
    Matricula,
)


class ModelosTest(TestCase):

    def setUp(self):
        self.classe = Classe.objects.get(numero=1)

        self.turma = Turma.objects.create(
            classe=self.classe,
            nome='A'
        )

        self.encarregado = Encarregado.objects.create(
            nome='Manuel Costa',
            bi='123456789LA001',
            telefone='900000000',
            morada='Luanda'
        )

        self.aluno = Aluno.objects.create(
            nome='João Costa',
            data_nascimento=date(2010, 5, 10),
            genero='M',
            telefone='911111111',
            morada='Luanda'
        )

        self.aluno.encarregados.add(self.encarregado)

    def test_aluno_nao_pode_ter_duas_matriculas(self):
        Matricula.objects.create(
            aluno=self.aluno,
            turma=self.turma
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Matricula.objects.create(
                    aluno=self.aluno,
                    turma=self.turma
                )

    def test_eliminar_aluno_preserva_registo(self):
        Matricula.objects.create(
            aluno=self.aluno,
            turma=self.turma
        )

        self.aluno.eliminar()

        self.aluno.refresh_from_db()

        self.assertIsNotNone(self.aluno.eliminado_em)
        self.assertTrue(
            Matricula.objects.filter(aluno=self.aluno).exists()
        )

    def test_nao_eliminar_unico_encarregado(self):
        with self.assertRaises(ValidationError):
            self.encarregado.eliminar()

        self.encarregado.refresh_from_db()

        self.assertIsNone(self.encarregado.eliminado_em)

