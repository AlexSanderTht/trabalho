from django import forms
from .models import Upload, InfoSuportePrimario
from a1hub.models import TbServiceOrder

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

class CadastroAtividadeForm(forms.Form):
    OSs = forms.ModelChoiceField(queryset=TbServiceOrder.objects.filter(tb_so_status="Contrato Ativo").order_by('-tb_so_num').all())

    def __init__(self, *args, **kwargs):
        super(CadastroAtividadeForm, self).__init__(*args, **kwargs)
        self.fields['OSs'].label = "Selecione a OS:"


