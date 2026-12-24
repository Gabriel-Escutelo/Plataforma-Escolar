from django.contrib.auth import views as auth_views
from django.urls import path
from . import views_auth

urlpatterns = [
    path('', views_auth.inicio, name='inicio'),
    path('entrar/', views_auth.EntrarView.as_view(), name='entrar'),
    path('registar/', views_auth.registar, name='registar'),
    path('sair/', views_auth.sair, name='sair'),
    path('perfil/', views_auth.perfil, name='perfil'),
    path('perfil/editar/', views_auth.editar_perfil, name='editar_perfil'),
    path('perfil/eliminar/', views_auth.eliminar_conta, name='eliminar_conta'),
    path('perfil/password/', views_auth.AlterarPasswordView.as_view(), name='alterar_password'),
    path('password/recuperar/', views_auth.RecuperarPasswordView.as_view(), name='password_reset'),
    path('password/recuperar/enviado/', auth_views.PasswordResetDoneView.as_view(template_name='escola/registration/password_reset_done.html'), name='password_reset_done'),
    path('password/redefinir/<uidb64>/<token>/', views_auth.ConfirmarPasswordView.as_view(), name='password_reset_confirm'),
    path('password/redefinir/concluido/', auth_views.PasswordResetCompleteView.as_view(template_name='escola/registration/password_reset_complete.html'), name='password_reset_complete'),
]
