from django import forms
from .models import Aluno


class AlunoForm(forms.ModelForm):

    class Meta:
        model = Aluno
        fields = '__all__'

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

        return encarregados
