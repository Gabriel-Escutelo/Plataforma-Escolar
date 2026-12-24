
from django.contrib import admin, messages
from django.contrib.auth.models import Group
from django.contrib.admin.templatetags.admin_urls import add_preserved_filters
from django.core.exceptions import ValidationError
from django.http import HttpResponseRedirect
from django.urls import reverse

from unfold.admin import ModelAdmin, StackedInline

from .forms import AlunoForm, MatriculaForm
from .models import (
    Classe,
    Turma,
    Encarregado,
    Aluno,
    Matricula,
)

# Título do painel administrativo
admin.site.index_title = "Administração do Sistema"

# =====================================================
# CONTAS E GRUPOS
# =====================================================

# Impedir a gestão de grupos pelo Django Admin.
admin.site.unregister(Group)


# =====================================================
# MATRÍCULA
# =====================================================

class MatriculaInline(StackedInline):
    model = Matricula
    form = MatriculaForm
    extra = 1
    min_num = 1
    max_num = 1
    validate_min = True
    can_delete = False


# =====================================================
# ELIMINAÇÃO LÓGICA
# =====================================================

class EliminacaoLogicaAdmin(ModelAdmin):
    actions = None
    delete_confirmation_template = (
        'admin/escola/confirmacao_eliminacao_logica.html'
    )

    def get_queryset(self, request):
        return super().get_queryset(request).filter(
            eliminado_em__isnull=True
        )

    def get_deleted_objects(self, objs, request):
        return [], {}, set(), []

    def delete_model(self, request, obj):
        obj.eliminar()

    def delete_queryset(self, request, queryset):
        for obj in queryset:
            obj.eliminar()

    def response_delete(self, request, obj_display, obj_id):
        if '_popup' in request.POST:
            return super().response_delete(
                request, obj_display, obj_id
            )

        self.message_user(
            request,
            f'"{obj_display}" foi marcado como eliminado.',
            level=messages.SUCCESS,
        )

        if self.has_change_permission(request, None):
            url = reverse(
                f'admin:{self.opts.app_label}_{self.opts.model_name}_changelist',
                current_app=self.admin_site.name,
            )

            preserved_filters = self.get_preserved_filters(request)

            url = add_preserved_filters(
                {
                    'preserved_filters': preserved_filters,
                    'opts': self.opts,
                },
                url,
            )
        else:
            url = reverse(
                'admin:index',
                current_app=self.admin_site.name
            )

        return HttpResponseRedirect(url)

    def delete_view(self, request, object_id, extra_context=None):
        try:
            return super().delete_view(
                request,
                object_id,
                extra_context=extra_context,
            )
        except ValidationError as erro:
            self.message_user(
                request,
                '; '.join(erro.messages),
                level=messages.ERROR,
            )

            url = reverse(
                f'admin:{self.opts.app_label}_{self.opts.model_name}_changelist',
                current_app=self.admin_site.name,
            )

            return HttpResponseRedirect(url)


# =====================================================
# ALUNOS
# =====================================================

@admin.register(Aluno)
class AlunoAdmin(EliminacaoLogicaAdmin):
    form = AlunoForm
    inlines = [MatriculaInline]
    list_display = ('nome', 'data_nascimento', 'genero', 'telefone')
    search_fields = ('nome', 'telefone')
    list_filter = ('genero',)
    ordering = ('nome',)


# =====================================================
# ENCARREGADOS
# =====================================================

@admin.register(Encarregado)
class EncarregadoAdmin(EliminacaoLogicaAdmin):
    list_display = ('nome', 'bi', 'telefone')
    search_fields = ('nome', 'bi', 'telefone')
    ordering = ('nome',)


# =====================================================
# TURMAS
# =====================================================

@admin.register(Turma)
class TurmaAdmin(ModelAdmin):
    list_display = ('nome', 'classe')
    search_fields = ('nome', 'classe__numero')
    ordering = ('classe__numero', 'nome')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return True


# =====================================================
# CLASSES
# =====================================================

@admin.register(Classe)
class ClasseAdmin(ModelAdmin):
    list_display = ('numero',)
    search_fields = ('numero',)
    ordering = ('numero',)

