from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .forms import AlunoForm

from .models import (
    Utilizador,
    Classe,
    Turma,
    Encarregado,
    Aluno,
    Matricula,
)


admin.site.register(Utilizador, UserAdmin)

class MatriculaInline(admin.StackedInline):
    model = Matricula
    extra = 1
    min_num = 1
    max_num = 1
    validate_min = True
    can_delete = False

@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    form = AlunoForm
    inlines = [MatriculaInline]
    list_display = (
        'nome',
        'data_nascimento',
        'genero',
        'telefone',
    )

    search_fields = (
        'nome',
        'telefone',
    )

    list_filter = (
        'genero',
    )

    ordering = (
        'nome',
    )


@admin.register(Encarregado)
class EncarregadoAdmin(admin.ModelAdmin):
    list_display = (
        'nome',
        'bi',
        'telefone',
    )

    search_fields = (
        'nome',
        'bi',
        'telefone',
    )

    ordering = (
        'nome',
    )


@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    list_display = (
        'nome',
        'classe',
    )

    search_fields = (
        'nome',
        'classe__numero',
    )

    ordering = (
        'classe__numero',
        'nome',
    )


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = (
        'numero',
    )

    search_fields = (
        'numero',
    )

    ordering = (
        'numero',
    )

