from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AutenticacaoTest(TestCase):
    def test_registo_cria_conta_staff_sem_superuser(self):
        response = self.client.post(reverse('registar'), {
            'username': 'utilizador1',
            'first_name': 'Ana',
            'last_name': 'Silva',
            'email': 'ana@example.com',
            'password1': 'UmaSenha-Forte-2026!',
            'password2': 'UmaSenha-Forte-2026!',
        })
        self.assertRedirects(response, reverse('perfil'))
        user = User.objects.get(username='utilizador1')
        self.assertTrue(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.groups.filter(name='Gestores Escolares').exists())

    def test_perfil_exige_autenticacao(self):
        response = self.client.get(reverse('perfil'))
        self.assertRedirects(response, f'{reverse("entrar")}?next={reverse("perfil")}')

    def test_utilizador_edita_apenas_o_proprio_perfil(self):
        user = User.objects.create_user(username='ana', password='Senha-forte-123!')
        self.client.force_login(user)
        response = self.client.post(reverse('editar_perfil'), {
            'first_name': 'Ana', 'last_name': 'Costa', 'email': 'ana@example.com',
        })
        self.assertRedirects(response, reverse('perfil'))
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'Ana')

    def test_eliminar_conta_preserva_dados_escolares(self):
        from datetime import date
        from escola.models import Aluno, Classe, Encarregado, Matricula, Turma

        user = User.objects.create_user(username='ana', password='Senha-forte-123!')
        encarregado = Encarregado.objects.create(
            nome='Encarregado Teste', bi='123456789LA099', telefone='900000000', morada='Luanda'
        )
        aluno = Aluno.objects.create(
            nome='Aluno Preservado', data_nascimento=date(2011, 1, 1), genero='M',
            telefone='911000000', morada='Luanda'
        )
        aluno.encarregados.add(encarregado)
        turma = Turma.objects.create(classe=Classe.objects.get(numero=1), nome='A')
        matricula = Matricula.objects.create(aluno=aluno, turma=turma)

        self.client.force_login(user)
        response = self.client.post(reverse('eliminar_conta'), {'password': 'Senha-forte-123!'})
        self.assertRedirects(response, reverse('entrar'))
        self.assertFalse(User.objects.filter(pk=user.pk).exists())
        self.assertTrue(Aluno.objects.filter(pk=aluno.pk).exists())
        self.assertTrue(Encarregado.objects.filter(pk=encarregado.pk).exists())
        self.assertTrue(Matricula.objects.filter(pk=matricula.pk).exists())

    def test_registo_nao_permite_escolher_privilegios(self):
        self.client.post(reverse('registar'), {
            'username': 'utilizador2', 'first_name': 'Joao', 'last_name': 'Santos',
            'email': 'joao@example.com', 'password1': 'OutraSenha-Forte-2026!',
            'password2': 'OutraSenha-Forte-2026!', 'is_superuser': 'on', 'is_staff': 'on',
        })
        user = User.objects.get(username='utilizador2')
        self.assertFalse(user.is_superuser)

    def test_conta_comum_acede_ao_painel_sem_ser_superutilizador(self):
        self.client.post(reverse('registar'), {
            'username': 'gestor', 'first_name': 'Gestor', 'last_name': 'Comum',
            'email': 'gestor@example.com', 'password1': 'Senha-Forte-2026!abc',
            'password2': 'Senha-Forte-2026!abc',
        })
        user = User.objects.get(username='gestor')
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(user.has_perm('escola.view_aluno'))
        self.assertTrue(user.has_perm('escola.add_aluno'))
        self.assertFalse(user.has_perm('escola.add_utilizador'))
        self.assertFalse(user.is_superuser)

    def test_login_e_logout(self):
        user = User.objects.create_user(
            username='conta', password='Senha-Forte-2026!abc', is_staff=True
        )
        grupo = Group.objects.get(name='Gestores Escolares')
        user.groups.add(grupo)
        response = self.client.post(reverse('entrar'), {
            'username': 'conta', 'password': 'Senha-Forte-2026!abc',
        })
        self.assertRedirects(response, reverse('admin:index'))
        response = self.client.post(reverse('sair'))
        self.assertRedirects(response, reverse('entrar'))

    def test_pedido_de_recuperacao_de_password(self):
        from django.core import mail
        User.objects.create_user(
            username='recuperar', email='recuperar@example.com',
            password='Senha-Forte-2026!abc'
        )
        response = self.client.post(reverse('password_reset'), {'email': 'recuperar@example.com'})
        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
