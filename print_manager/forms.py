from django import forms
from .models import PrintRequest

class PrintRequestForm(forms.ModelForm):
    class Meta:
        model = PrintRequest
        fields = ['name','email','whatsapp','turma','justification','filament_color','details','file']
        widgets = {
            'justification': forms.Textarea(attrs={
                'placeholder':'Justifique o porque, disciplina, projeto de sua impressão',
                'rows':3
            }),
            'details': forms.Textarea(attrs={'placeholder':'Tamanho, se precisa ser feita por etapas', 'rows':3}),
        }

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if f:
            # limitar tamanho (exemplo 20MB)
            if f.size > 20*1024*1024:
                raise forms.ValidationError('Arquivo muito grande (máx 20MB).')
        return f
