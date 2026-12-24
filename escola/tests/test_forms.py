from datetime import date
from django.test import TestCase
from django.core.exceptions import ValidationError

from escola.forms import AlunoForm, MatriculaForm
from escola.models import Aluno, Classe, Encarregado, Matricula, Turma


class FormulariosEscolaresTest(TestCase):
    def setUp(self):
        self.classe = Classe.objects.get(numero=1)
        self.encarregado = Encarregado.objects.create(
            nome='Maria Costa', bi='123456789LA002', telefone='923000000', morada='Luanda'
        )

    def criar_aluno(self, nome):
        aluno = Aluno.objects.create(
            nome=nome, data_nascimento=date(2012, 1, 1), genero='M',
            telefone='923111111', morada='Luanda'
        )
        aluno.encarregados.add(self.encarregado)
        return aluno

    def test_aluno_exige_pelo_menos_um_encarregado(self):
        form = AlunoForm(data={
            'nome': 'Aluno Teste', 'data_nascimento': '2012-01-01', 'genero': 'M',
            'telefone': '923111111', 'morada': 'Luanda', 'encarregados': [],
        })
        self.assertFalse(form.is_valid())
        self.assertIn('encarregados', form.errors)


    def test_aluno_nao_pode_ter_mais_de_dois_encarregados(self):
        segundo = Encarregado.objects.create(
            nome='Pedro Costa', bi='123456789LA003', telefone='923000001', morada='Luanda'
        )
        terceiro = Encarregado.objects.create(
            nome='Paulo Costa', bi='123456789LA004', telefone='923000002', morada='Luanda'
        )
        form = AlunoForm(data={
            'nome': 'Aluno Teste', 'data_nascimento': '2012-01-01', 'genero': 'M',
            'telefone': '923111111', 'morada': 'Luanda',
            'encarregados': [self.encarregado.pk, segundo.pk, terceiro.pk],
        })
        self.assertFalse(form.is_valid())
        self.assertIn('encarregados', form.errors)

    def test_nao_cria_turma_b_sem_minimo_de_alunos_na_a(self):
        aluno = self.criar_aluno('Aluno Um')
        form = MatriculaForm(data={'classe': self.classe.pk, 'nome': 'B'}, instance=Matricula(aluno=aluno))
        self.assertFalse(form.is_valid())
        self.assertIn('Turma B', str(form.errors))
        self.assertFalse(Turma.objects.filter(classe=self.classe, nome='B').exists())

    def test_cria_turma_a_juntamente_com_matricula(self):
        aluno = self.criar_aluno('Aluno Dois')
        form = MatriculaForm(data={'classe': self.classe.pk, 'nome': 'A'}, instance=Matricula(aluno=aluno))
        self.assertTrue(form.is_valid(), form.errors)
        matricula = form.save()
        self.assertEqual(matricula.turma.nome, 'A')
        self.assertTrue(Turma.objects.filter(pk=matricula.turma.pk).exists())
