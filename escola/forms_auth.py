from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()


class RegistoForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, label='Nome', required=True)
    last_name = forms.CharField(max_length=150, label='Apelido', required=True)
    email = forms.EmailField(label='E-mail', required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Este endereço de e-mail já está registado.')
        return email


class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Nome de utilizador')
    password = forms.CharField(label='Palavra-passe', widget=forms.PasswordInput)


class PerfilForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        labels = {'first_name': 'Nome', 'last_name': 'Apelido', 'email': 'E-mail'}

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Este endereço de e-mail já está associado a outra conta.')
        return email


class EliminarContaForm(forms.Form):
    password = forms.CharField(label='Palavra-passe actual', widget=forms.PasswordInput)

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_password(self):
        password = self.cleaned_data['password']
        if not self.user.check_password(password):
            raise ValidationError('A palavra-passe está incorrecta.')
        return password
