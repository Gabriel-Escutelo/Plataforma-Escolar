from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView, PasswordResetView, PasswordResetConfirmView
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST

from .forms_auth import RegistoForm, LoginForm, PerfilForm, EliminarContaForm

User = get_user_model()


class EntrarView(LoginView):
    template_name = 'escola/registration/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True


def inicio(request):
    return redirect('admin:index' if request.user.is_authenticated else 'entrar')


def registar(request):
    if request.user.is_authenticated:
        return redirect('perfil')
    form = RegistoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        # Conta normal com acesso ao painel escolar; nunca superutilizador.
        user.is_staff = True
        user.is_superuser = False
        user.save()
        grupo, _ = Group.objects.get_or_create(name='Gestores Escolares')
        user.groups.add(grupo)
        login(request, user)
        messages.success(request, 'A tua conta foi criada com sucesso.')
        return redirect('perfil')
    return render(request, 'escola/registration/registo.html', {'form': form})


@login_required
def perfil(request):
    return render(request, 'escola/registration/perfil.html', {'form': PerfilForm(instance=request.user)})


@login_required
def editar_perfil(request):
    form = PerfilForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Os teus dados foram actualizados.')
        return redirect('perfil')
    return render(request, 'escola/registration/editar_perfil.html', {'form': form})


@login_required
def eliminar_conta(request):
    form = EliminarContaForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, 'A tua conta foi eliminada. Os dados escolares foram preservados.')
        return redirect('entrar')
    return render(request, 'escola/registration/eliminar_conta.html', {'form': form})


class AlterarPasswordView(PasswordChangeView):
    template_name = 'escola/registration/alterar_password.html'
    success_url = reverse_lazy('perfil')

    def form_valid(self, form):
        response = super().form_valid(form)
        update_session_auth_hash(self.request, self.request.user)
        messages.success(self.request, 'A palavra-passe foi alterada.')
        return response


class RecuperarPasswordView(PasswordResetView):
    template_name = 'escola/registration/recuperar_password.html'
    email_template_name = 'escola/registration/password_reset_email.html'
    subject_template_name = 'escola/registration/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')


class ConfirmarPasswordView(PasswordResetConfirmView):
    template_name = 'escola/registration/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')


@require_POST
def sair(request):
    logout(request)
    return redirect('entrar')
