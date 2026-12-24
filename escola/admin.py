from django.contrib import admin, messages
from django.contrib.auth.models import Group
from django.contrib.admin.templatetags.admin_urls import add_preserved_filters
from django.core.exceptions import ValidationError
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from django.utils.safestring import mark_safe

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
    fields = ('classe', 'nome')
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
    exclude = ('eliminado_em',)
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
    exclude = ('eliminado_em', 'eliminado_com_aluno')
    list_display = ('nome', 'bi', 'telefone')
    search_fields = ('nome', 'bi', 'telefone')
    ordering = ('nome',)


# =====================================================
# TURMAS
# =====================================================

@admin.register(Turma)
class TurmaAdmin(ModelAdmin):
    change_form_template = 'admin/escola/readonly_change_form.html'
    list_display = ('nome', 'classe', 'quantidade_alunos')
    search_fields = ('nome', 'classe__numero')
    ordering = ('classe__numero', 'nome')
    fields = ('classe', 'nome', 'alunos_matriculados')
    readonly_fields = ('classe', 'nome', 'alunos_matriculados')

    @admin.display(description='Alunos activos')
    def quantidade_alunos(self, obj):
        return obj.matriculas.filter(
            aluno__eliminado_em__isnull=True
        ).count()

    @admin.display(description='Alunos matriculados')
    def alunos_matriculados(self, obj):
        matriculas = obj.matriculas.select_related('aluno').filter(
            aluno__eliminado_em__isnull=True
        ).order_by('aluno__nome')

        if not matriculas.exists():
            return mark_safe(
                '<div class="carrossel-empty-state">'
                '<strong>Esta turma ainda não tem alunos activos.</strong>'
                '<span>Os alunos aparecerão aqui depois de serem matriculados.</span>'
                '</div>'
            )

        linhas = format_html_join(
            '',
            '<li class="carrossel-student-row">'
            '<span class="carrossel-student-avatar">{}</span>'
            '<span class="carrossel-student-info">'
            '<a href="{}">{}</a>'
            '<small>{}</small>'
            '</span></li>',
            (
                (
                    matricula.aluno.nome[:1].upper(),
                    reverse(
                        'admin:escola_aluno_change',
                        args=[matricula.aluno_id],
                    ),
                    matricula.aluno.nome,
                    matricula.aluno.telefone,
                )
                for matricula in matriculas
            ),
        )

        return format_html(
            '<div class="carrossel-students-panel">'
            '<div class="carrossel-students-heading">'
            '<strong>{} aluno(s) activo(s)</strong>'
            '<span>Lista de alunos desta turma</span>'
            '</div><ul class="carrossel-students-list">{}</ul></div>',
            matriculas.count(),
            linhas,
        )

    def has_add_permission(self, request):
        return False

    # Permitir abrir a página de detalhes, mas todos os campos são só de leitura.
    def has_change_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return True


# =====================================================
# CLASSES
# =====================================================

@admin.register(Classe)
class ClasseAdmin(ModelAdmin):
    change_form_template = 'admin/escola/readonly_change_form.html'
    list_display = ('numero',)
    search_fields = ('numero',)
    ordering = ('numero',)

    fields = ('numero', 'turmas_associadas')
    readonly_fields = ('turmas_associadas',)

    @admin.display(description='Turmas associadas')
    def turmas_associadas(self, obj):
        turmas = obj.turmas.all().order_by('nome')

        if not turmas.exists():
            return mark_safe(
                '<div class="carrossel-empty-state">'
                '<strong>Esta classe ainda não tem turmas.</strong>'
                '<span>As turmas aparecerão aqui depois de serem criadas.</span>'
                '</div>'
            )

        linhas = format_html_join(
            '',
            '<li><a href="{}">{}</a></li>',
            (
                (
                    reverse(
                        'admin:escola_turma_change',
                        args=[turma.pk],
                    ),
                    turma.get_nome_display(),
                )
                for turma in turmas
            ),
        )

        return format_html(
            '<div class="carrossel-students-panel">'
            '<div class="carrossel-students-heading">'
            '<strong>{} turma(s)</strong>'
            '<span>Turmas pertencentes a esta classe</span>'
            '</div><ul class="carrossel-students-list">{}</ul></div>',
            turmas.count(),
            linhas,
        )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
