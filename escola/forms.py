from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.db import transaction

from .models import (
    Aluno,
    Classe,
    Encarregado,
    Matricula,
    Turma,
)


class AlunoForm(forms.ModelForm):

    class Meta:
        model = Aluno
        fields = ('nome', 'data_nascimento', 'genero', 'telefone', 'morada', 'encarregados')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        encarregados_atuais = []

        if self.instance.pk:
            encarregados_atuais = (
                self.instance.encarregados.values_list(
                    'pk',
                    flat=True
                )
            )

        self.fields['encarregados'].queryset = (
            Encarregado.objects.filter(
                Q(eliminado_em__isnull=True)
                | Q(pk__in=encarregados_atuais)
            ).distinct()
        )

    def clean_encarregados(self):
        encarregados = self.cleaned_data.get('encarregados')

        if not encarregados:
            raise forms.ValidationError(
                'O aluno deve ter pelo menos um encarregado.'
            )

        if encarregados.count() > 2:
            raise forms.ValidationError(
                'O aluno não pode ter mais de dois encarregados.'
            )

        if self.instance.pk:
            encarregados_atuais = (
                self.instance.encarregados.values_list(
                    'pk',
                    flat=True
                )
            )
        else:
            encarregados_atuais = []

        novos_eliminados = encarregados.filter(
            eliminado_em__isnull=False
        ).exclude(
            pk__in=encarregados_atuais
        )

        if novos_eliminados.exists():
            raise forms.ValidationError(
                'Não é possível associar um encarregado eliminado.'
            )

        return encarregados


class MatriculaForm(forms.ModelForm):

    classe = forms.ModelChoiceField(
        queryset=Classe.objects.all(),
        label='Classe'
    )

    nome = forms.ChoiceField(
        choices=Turma.LETRAS,
        label='Turma'
    )

    class Meta:
        model = Matricula
        fields = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.pk and self.instance.turma_id:
            self.fields['classe'].initial = self.instance.turma.classe
            self.fields['nome'].initial = self.instance.turma.nome

    def clean(self):
        dados = super().clean()

        classe = dados.get('classe')
        nome = dados.get('nome')

        if not classe or not nome:
            return dados

        turma_existente = Turma.objects.filter(
            classe=classe,
            nome=nome
        ).exists()

        if turma_existente:
            return dados

        if nome == 'B':
            turma_anterior = 'A'

        elif nome == 'C':
            turma_anterior = 'B'

        else:
            return dados

        matriculas = Matricula.objects.filter(
            turma__classe=classe,
            turma__nome=turma_anterior,
            aluno__eliminado_em__isnull=True
        )

        if self.instance.aluno_id:
            matriculas = matriculas.exclude(
                aluno_id=self.instance.aluno_id
            )

        quantidade = matriculas.count()

        if quantidade < 3:
            raise forms.ValidationError(
                f'A Turma {nome} só pode ser criada quando a '
                f'Turma {turma_anterior} tiver pelo menos 3 '
                f'alunos activos, sem contar o aluno transferido.'
            )

        return dados

    def save(self, commit=True):
        matricula = super().save(commit=False)
        classe = self.cleaned_data['classe']
        nome = self.cleaned_data['nome']

        if not commit:
            turma = Turma.objects.filter(classe=classe, nome=nome).first()
            if turma is None:
                raise ValidationError(
                    'A turma só pode ser criada ao guardar a matrícula, '
                    'para evitar turmas sem alunos.'
                )
            matricula.turma = turma
            return matricula

        # A turma e a matrícula são criadas/actualizadas na mesma transacção.
        with transaction.atomic():
            turma, _ = Turma.objects.get_or_create(classe=classe, nome=nome)
            matricula.turma = turma
            matricula.save()
            self.save_m2m()
        return matricula

