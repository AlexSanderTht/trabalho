from django import forms
from .models import Upload, InfoSuportePrimario


class UploadForm(forms.ModelForm):
    class Meta:
        model = Upload
        fields = ('os', 'sistema', 'revisao','image', 'substituir',)
        widgets = {
            'substituir': forms.HiddenInput(),

        }
        labels = {
            "image": "",
            "os": "OS",
            "sistema": "Sistema",
            "revisao": "Revisão"
        }

    def __init__(self, *args, **kwargs):
        super(UploadForm, self).__init__(*args, **kwargs)
        self.fields['image'].required = False
        self.fields['os'].widget.attrs['placeholder'] = 'OSXXXX'
        self.fields['sistema'].widget.attrs['placeholder'] = 'SXXX'
        self.fields['revisao'].widget.attrs['placeholder'] = 'RX'

class FormConfirmacaoArquivo(forms.Form):
    Confirmacao = forms.CharField()

class FormInfoSuportes(forms.ModelForm):
    class Meta:
        model = InfoSuportePrimario
        fields = ('__all__')
