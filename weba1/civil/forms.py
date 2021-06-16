import os
from a1hub.models import TbServiceOrder
from django import forms
from .models import *
from .RetornarUserAtividade import *
class AdicionarOrdemDeServicoForm(forms.ModelForm):
    class Meta:
        model = OrdemServico
        fields = ('DataFinalPlanejamento',)

    def __init__(self, *args, **kwargs):
        super(AdicionarOrdemDeServicoForm, self).__init__(*args, **kwargs)
        self.fields['DataFinalPlanejamento'].label = "Prazo Final:"
        self.fields['DataFinalPlanejamento'].required = True


class CadastroAtividadeForm(forms.ModelForm):
    DataEstudo = forms.DateField()
    DataCalculo = forms.DateField()
    DataModelagem = forms.DateField()
    DataDocumento = forms.DateField()
    DataVerificacao = forms.DateField()
    DataPrazoIntegracao = forms.DateField()
    ResponsavelEstudo = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())
    ResponsavelCalculo = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())
    ResponsavelModelagem = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())
    ResponsavelDocumento = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())
    ResponsavelVerificacao = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())
    ResponsavelIntegracao = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())
    ResponsavelEmissaoFrm = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())

    class Meta:
        model=Atividade
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(CadastroAtividadeForm, self).__init__(*args, **kwargs)
        self.fields['OS'].label = "OS:"
        self.fields['Disciplina'].label = "Disciplina:"
        self.fields['Status'].label = "Status:"
        self.fields['CodigoDocumento'].label = "Código do Documento:"
        self.fields['Revisao'].label = "Revisão:"
        self.fields['QtdDesenhos'].label = "Quantidade de Desenhos:"
        self.fields['Tag'].label = "TAG de Referência:"
        self.fields['ComentarioCliente'].label = "Comentário do Cliente:"
        self.fields['StatusPDMSEngVolumetrica'].label = "Status do PDMS/Engenharia Volumétrica:"
        self.fields['AreaCorrespondente'].label = "Área do Projeto:"
        self.fields['Descricao'].label = "Descrição/Observações:"
        self.fields['TipoDocumento'].label = "Tipo do Documento:"
        self.fields['Finalidade'].label = "Finalidade:"
        self.fields['DataEstudo'].label = "Data Prazo para o Estudo(Se Necessário):"
        self.fields['DataCalculo'].label = "Data Prazo para o Cálculo(Se Necessário):"
        self.fields['DataModelagem'].label = "Data Prazo para a Modelagem(Se Necessário):"
        self.fields['DataDocumento'].label = "Data Prazo para o Documento(Se Necessário):"
        self.fields['DataVerificacao'].label = "Data Prazo para a Verificação(Se Necessário):"
        self.fields['ResponsavelEstudo'].label = "Responsável Estudo:"
        self.fields['ResponsavelCalculo'].label = "Responsável Cálculo:"
        self.fields['ResponsavelModelagem'].label = "Responsável Modelo:"
        self.fields['ResponsavelDocumento'].label = "Responsável Documento:"
        self.fields['ResponsavelVerificacao'].label = "Responsável Verificação:"
        self.fields['ResponsavelIntegracao'].label = "Responsável Integração:"
        self.fields['ResponsavelEmissaoFrm'].label = "Responsável Emissão:"
        self.fields['DataPrazoIntegracao'].label = "Data Final para Integração:"
        self.fields['DataPrazoEmissao'].label = "Data Final para Emissão:"

        self.fields['OS'].required = True
        self.fields['Disciplina'].required = True
        self.fields['Status'].required = True
        self.fields['CodigoDocumento'].required = True
        self.fields['Revisao'].required = True
        self.fields['QtdDesenhos'].required = True
        self.fields['Tag'].required = True
        self.fields['AreaCorrespondente'].required = True
        self.fields['TipoDocumento'].required = True
        self.fields['Finalidade'].required = True
        self.fields['DataEstudo'].required = False
        self.fields['DataCalculo'].required = False
        self.fields['DataModelagem'].required = False
        self.fields['DataDocumento'].required = False
        self.fields['DataVerificacao'].required = False
        self.fields['ResponsavelEstudo'].required = False
        self.fields['ResponsavelCalculo'].required = False
        self.fields['ResponsavelModelagem'].required = False
        self.fields['ResponsavelDocumento'].required = False
        self.fields['ResponsavelVerificacao'].required = False
        self.fields['ResponsavelEmissaoFrm'].required = True
        self.fields['ResponsavelIntegracao'].required = False
        self.fields['DataPrazoIntegracao'].required = True
        self.fields['DataPrazoEmissao'].required = True

    def getDatas(self, ID):
        Estudos = ConceitoEstudo.objects.filter(Atividade=ID).order_by('-DataCadastro')
        Ativ = Atividade.objects.filter(id=ID).first()
        if(len(Estudos) > 0):
            self.fields['DataEstudo'].initial = Estudos[0].DataPlanejamentoInterno
            self.fields['ResponsavelEstudo'].initial = RetornarUsuarioID(Estudos[0].Responsavel)

        Calculos = Calculo.objects.filter(Atividade=ID).order_by('-DataCadastro')
        if (len(Calculos) > 0):
            self.fields['DataCalculo'].initial = Calculos[0].DataPlanejamentoInterno
            self.fields['ResponsavelCalculo'].initial = RetornarUsuarioID(Calculos[0].Responsavel)

        Modelos = Modelo.objects.filter(Atividade=ID).order_by('-DataCadastro')
        if (len(Modelos) > 0):
            self.fields['DataModelagem'].initial = Modelos[0].DataPlanejamentoInterno
            self.fields['ResponsavelModelagem'].initial = RetornarUsuarioID(Modelos[0].Responsavel)

        Documentos = Documento.objects.filter(Atividade=ID).order_by('-DataCadastro')
        if (len(Documentos) > 0):
            self.fields['DataDocumento'].initial = Documentos[0].DataPlanejamentoInterno
            self.fields['ResponsavelDocumento'].initial = RetornarUsuarioID(Documentos[0].Responsavel)

        Verificacoes = Verificacao.objects.filter(Atividade=ID).order_by('-DataCadastro')
        if (len(Verificacoes) > 0):
            self.fields['DataVerificacao'].initial = Verificacoes[0].DataPlanejamentoInterno
            self.fields['ResponsavelVerificacao'].initial = RetornarUsuarioID(Verificacoes[0].Responsavel)

        Integracoes = Integracao.objects.filter(Atividade=ID).order_by('-DataCadastro')
        if (len(Integracoes) > 0):
            self.fields['DataPrazoIntegracao'].initial = Integracoes[0].DataPrazoIntegracao
            self.fields['ResponsavelIntegracao'].initial = RetornarUsuarioID(Integracoes[0].Responsavel)

        self.fields['ResponsavelEmissaoFrm'].initial = RetornarUsuarioID(Ativ.ResponsavelEmissao)

class ProjetoReferenciaForm(forms.ModelForm):

    class Meta:
        model=ProjetoReferencia
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(ProjetoReferenciaForm, self).__init__(*args, **kwargs)
        self.fields['Titulo'].label = "Título:"
        self.fields['Descricao'].label = "Comentários:"
        self.fields['Titulo'].required = True
        self.fields['Descricao'].required = True

class ComentariosForm(forms.ModelForm):

    class Meta:
        model=ComentarioAtividade
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(ComentariosForm, self).__init__(*args, **kwargs)
        self.fields['Comentario'].label = "Comentários:"
        self.fields['Comentario'].required = True

class HoldsForm(forms.ModelForm):

    class Meta:
        model=Hold
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(HoldsForm, self).__init__(*args, **kwargs)
        self.fields['Comentarios'].label = "Comentários:"
        self.fields['ComentariosEmitidoComHold'].label = "Comentários para seguir com hold:"
        self.fields['ComentariosHoldResolvido'].label = "Comentários de resolução do hold:"
        self.fields['Comentarios'].required = True
        self.fields['TituloHold'].required = True
        self.fields['TituloHold'].label = "Título:"

class EmissaoForm(forms.ModelForm):
    CodigoDocumento = forms.CharField()
    Revisao = forms.CharField()

    class Meta:
        model = Atividade
        fields = '__all__'
    def __init__(self, *args, **kwargs):
        super(EmissaoForm, self).__init__(*args, **kwargs)
        self.fields['OS'].label = "OS:"
        self.fields['CodigoDocumento'].label = "Código do Documento:"
        self.fields['Revisao'].label = "Revisão:"
        self.fields['CodigoDocumento'].required = False
        self.fields['Revisao'].required = False


class ConceitoEstudoForm(forms.ModelForm):
    CodigoDocumento = forms.CharField()
    Revisao = forms.CharField()
    DataEstudo = forms.DateField()
    ResponsavelEstudo = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())
    class Meta:
        model=ConceitoEstudo
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(ConceitoEstudoForm, self).__init__(*args, **kwargs)
        self.fields['OS'].label = "OS:"
        self.fields['CodigoDocumento'].label = "Código do Documento:"
        self.fields['Revisao'].label = "Revisão:"
        self.fields['CodigoDocumento'].required = False
        self.fields['Revisao'].required = False
        self.fields['DataEstudo'].required = False
        self.fields['DataConclusao'].required = False
        self.fields['ResponsavelEstudo'].required = False
        self.fields['ResponsavelEstudo'].label = "Usuário Responsável:"
        self.fields['DataEstudo'].label = "Data:"


    def getData(self, IDAtividade, IDEstudo, UsuarioAtual):
        Ativ = Atividade.objects.filter(id=IDAtividade)[0]
        Estud = ConceitoEstudo.objects.filter(id=IDEstudo)[0]
        self.fields['CodigoDocumento'].initial = Ativ.CodigoDocumento
        self.fields['Revisao'].initial = Ativ.Revisao
        self.fields['ResponsavelEstudo'].initial = Usuario.objects.filter(UsuarioLoginA1=UsuarioAtual)[0]
        self.fields['DataEstudo'].initial = date.today;

    def filename(self):
        return os.path.basename(self.ArquivoPDF.name)


class CalculoForm(forms.ModelForm):
    CodigoDocumento = forms.CharField()
    Revisao = forms.CharField()
    DataCalculo = forms.DateField()
    ResponsavelCalculo = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())

    class Meta:
        model=Calculo
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(CalculoForm, self).__init__(*args, **kwargs)
        self.fields['OS'].label = "OS:"
        self.fields['CodigoDocumento'].label = "Código do Documento:"
        self.fields['Revisao'].label = "Revisão:"
        self.fields['CodigoDocumento'].required = False
        self.fields['Revisao'].required = False
        self.fields['ResponsavelCalculo'].required = False
        self.fields['DataCalculo'].required = False
        self.fields['DataConclusao'].required = False
        self.fields['ResponsavelCalculo'].label = "Usuário Responsável:"
        self.fields['DataCalculo'].label = "Data:"




    def getData(self, IDAtividade, IDCalculo, UsuarioAtual):
        Ativ = Atividade.objects.filter(id=IDAtividade)[0]
        Calcul = Calculo.objects.filter(id=IDCalculo)[0]
        self.fields['CodigoDocumento'].initial = Ativ.CodigoDocumento
        self.fields['Revisao'].initial = Ativ.Revisao
        self.fields['ResponsavelCalculo'].initial = Usuario.objects.filter(UsuarioLoginA1=UsuarioAtual)[0]
        self.fields['DataCalculo'].initial = date.today;




class ModeloForm(forms.ModelForm):
    CodigoDocumento = forms.CharField()
    Revisao = forms.CharField()
    DataModelo = forms.DateField()
    ResponsavelModelo = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())

    class Meta:
        model=Modelo
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(ModeloForm, self).__init__(*args, **kwargs)
        self.fields['OS'].label = "OS:"
        self.fields['CodigoDocumento'].label = "Código do Documento:"
        self.fields['Revisao'].label = "Revisão:"
        self.fields['CodigoDocumento'].required = False
        self.fields['Revisao'].required = False
        self.fields['ResponsavelModelo'].required = False
        self.fields['DataModelo'].required = False
        self.fields['DataConclusao'].required = False
        self.fields['ResponsavelModelo'].label = "Usuário Responsável:"
        self.fields['DataModelo'].label = "Data:"


    def getData(self, IDAtividade, IDModelo, UsuarioAtual):
        Ativ = Atividade.objects.filter(id=IDAtividade)[0]
        Model = Modelo.objects.filter(id=IDModelo)[0]
        self.fields['CodigoDocumento'].initial = Ativ.CodigoDocumento
        self.fields['Revisao'].initial = Ativ.Revisao
        self.fields['ResponsavelModelo'].initial = Usuario.objects.filter(UsuarioLoginA1=UsuarioAtual)[0]
        self.fields['DataModelo'].initial = date.today;

    def filename(self):
        return os.path.basename(self.ArquivoPDF.name)

class VerificacaoForm(forms.ModelForm):
    CodigoDocumento = forms.CharField()
    Revisao = forms.CharField()
    DataVerificacao = forms.DateField()
    ResponsavelVerificacao = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())

    class Meta:
        model=Verificacao
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(VerificacaoForm, self).__init__(*args, **kwargs)
        self.fields['OS'].label = "OS:"
        self.fields['CodigoDocumento'].label = "Código do Documento:"
        self.fields['Revisao'].label = "Revisão:"
        self.fields['CodigoDocumento'].required = False
        self.fields['Revisao'].required = False
        self.fields['ResponsavelVerificacao'].required = False
        self.fields['DataVerificacao'].required = False
        self.fields['DataConclusao'].required = False
        self.fields['ResponsavelVerificacao'].label = "Usuário Responsável:"
        self.fields['DataVerificacao'].label = "Data:"


    def getData(self, IDAtividade, IDVerificacao, UsuarioAtual):
        Ativ = Atividade.objects.filter(id=IDAtividade)[0]
        VerificacaoModel = Verificacao.objects.filter(id=IDVerificacao).first()
        DetPreenchimento = DetalhesPreenchimento.objects.filter(Verificacao=IDVerificacao).first()
        self.fields['CodigoDocumento'].initial = Ativ.CodigoDocumento
        self.fields['Revisao'].initial = Ativ.Revisao
        self.fields['ResponsavelVerificacao'].initial = Usuario.objects.filter(UsuarioLoginA1=UsuarioAtual).first()
        self.fields['DataVerificacao'].initial = date.today;


    def filename(self):
        return os.path.basename(self.ArquivoPDF.name)

class IntegracaoForm(forms.Form):
    OSAtiv = forms.CharField()
    DisciplinaAtiv = forms.CharField()
    CodigoDocumentoAtiv = forms.CharField()
    RevisaoAtiv = forms.CharField()
    TagAtiv = forms.CharField()
    AreaCorrespondenteAtiv = forms.CharField()
    DescricaoAtiv = forms.CharField(widget=forms.Textarea)
    TipoDocumentoAtiv = forms.CharField()
    FinalidadeAtiv = forms.CharField()

    def __init__(self, *args, **kwargs):
        super(IntegracaoForm, self).__init__(*args, **kwargs)
        self.fields['OSAtiv'].label = "OS:"
        self.fields['CodigoDocumentoAtiv'].label = "Código do Documento:"
        self.fields['RevisaoAtiv'].label = "Revisão:"
        self.fields['DescricaoAtiv'].label = "Descrição:"
        self.fields['DisciplinaAtiv'].label = "Disciplina:"
        self.fields['TagAtiv'].label = "TAG de Referência:"
        self.fields['AreaCorrespondenteAtiv'].label = "Área do Projeto:"
        self.fields['TipoDocumentoAtiv'].label = "Tipo do Documento:"
        self.fields['FinalidadeAtiv'].label = "Finalidade"

    def getData(self, IDAtividade):
        Ativ = Atividade.objects.filter(id=IDAtividade).first()
        self.fields['OSAtiv'].initial = Ativ.OS
        self.fields['CodigoDocumentoAtiv'].initial = Ativ.CodigoDocumento
        self.fields['RevisaoAtiv'].initial = Ativ.Revisao
        self.fields['DescricaoAtiv'].initial = Ativ.Descricao
        self.fields['DisciplinaAtiv'].initial = Ativ.Disciplina
        self.fields['TagAtiv'].initial = Ativ.Tag
        self.fields['AreaCorrespondenteAtiv'].initial = Ativ.AreaCorrespondente
        self.fields['TipoDocumentoAtiv'].initial = Ativ.TipoDocumento
        self.fields['FinalidadeAtiv'].initial = Ativ.Finalidade

class ItemIntegracaoForm(forms.Form):
    OSAtiv = forms.CharField()
    DisciplinaAtiv = forms.CharField()
    CodigoDocumentoAtiv = forms.CharField()
    RevisaoAtiv = forms.CharField()
    TagAtiv = forms.CharField()
    AreaCorrespondenteAtiv = forms.CharField()
    DescricaoAtiv = forms.CharField(widget=forms.Textarea)
    TipoDocumentoAtiv = forms.CharField()
    FinalidadeAtiv = forms.CharField()
    ObservacaoIntegracao = forms.CharField(widget=forms.Textarea)
    ObservacaoIntegrador = forms.CharField(widget=forms.Textarea)
    StatusIntegracao = forms.ModelChoiceField(queryset=StatusIntegracao.objects.order_by('Status').all())
    Arquivo = forms.FileField()
    AreaIntegracao = forms.CharField()
    NomeArquivo = forms.CharField()


    def __init__(self, *args, **kwargs):
        super(ItemIntegracaoForm, self).__init__(*args, **kwargs)
        self.fields['OSAtiv'].label = "OS:"
        self.fields['CodigoDocumentoAtiv'].label = "Código do Documento:"
        self.fields['RevisaoAtiv'].label = "Revisão:"
        self.fields['DescricaoAtiv'].label = "Descrição:"
        self.fields['DisciplinaAtiv'].label = "Disciplina:"
        self.fields['TagAtiv'].label = "TAG de Referência:"
        self.fields['AreaCorrespondenteAtiv'].label = "Área do Projeto:"
        self.fields['TipoDocumentoAtiv'].label = "Tipo do Documento:"
        self.fields['FinalidadeAtiv'].label = "Finalidade"
        self.fields['ObservacaoIntegracao'].label = "Observação da Integração:"
        self.fields['ObservacaoIntegrador'].label = "Observação do Integrador:"
        self.fields['StatusIntegracao'].label = "Status:"
        self.fields['AreaIntegracao'].label = "Disciplina Responsavel:"
        self.fields['Arquivo'].label = "Anexo:"

    def getData(self, IDAtividade, IDItemIntegracao):
        Ativ = Atividade.objects.filter(id=IDAtividade).first()
        ItemIntegreq = ItemIntegracao.objects.filter(id=IDItemIntegracao).first()
        IntegrReq = ItemIntegreq.Integracao
        self.fields['OSAtiv'].initial = Ativ.OS
        self.fields['CodigoDocumentoAtiv'].initial = Ativ.CodigoDocumento
        self.fields['RevisaoAtiv'].initial = Ativ.Revisao
        self.fields['DescricaoAtiv'].initial = Ativ.Descricao
        self.fields['DisciplinaAtiv'].initial = Ativ.Disciplina
        self.fields['TagAtiv'].initial = Ativ.Tag
        self.fields['AreaCorrespondenteAtiv'].initial = Ativ.AreaCorrespondente
        self.fields['TipoDocumentoAtiv'].initial = Ativ.TipoDocumento
        self.fields['FinalidadeAtiv'].initial = Ativ.Finalidade
        self.fields['ObservacaoIntegracao'].initial = IntegrReq.Observacao
        self.fields['ObservacaoIntegrador'].initial = ItemIntegreq.ObservacaoIntegrador
        self.fields['StatusIntegracao'].initial = ItemIntegreq.StatusIntegracao
        self.fields['Arquivo'].initial =ItemIntegreq.AnexoComentario
        self.fields['AreaIntegracao'].initial = ItemIntegreq.DisciplinaIntegracao
        if(ItemIntegreq.AnexoComentario):
            self.fields['NomeArquivo'].initial = os.path.basename(ItemIntegreq.AnexoComentario.name)



class DocumentoForm(forms.ModelForm):
    CodigoDocumento = forms.CharField()
    Revisao = forms.CharField()
    DataDocumento = forms.DateField()
    ResponsavelDocumento = forms.ModelChoiceField(queryset=Usuario.objects.order_by('Nome').all())

    class Meta:
        model=Documento
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(DocumentoForm, self).__init__(*args, **kwargs)
        self.fields['OS'].label = "OS:"
        self.fields['CodigoDocumento'].label = "Código do Documento:"
        self.fields['Revisao'].label = "Revisão:"
        self.fields['CodigoDocumento'].required = False
        self.fields['Revisao'].required = False
        self.fields['ResponsavelDocumento'].required = False
        self.fields['DataDocumento'].required = False
        self.fields['DataConclusao'].required = False
        self.fields['ResponsavelDocumento'].label = "Usuário Responsável:"
        self.fields['DataDocumento'].label = "Data:"


    def getData(self, IDAtividade, IDDocumento, UsuarioAtual):
        Ativ = Atividade.objects.filter(id=IDAtividade)[0]
        Doc = Documento.objects.filter(id=IDDocumento)[0]
        self.fields['CodigoDocumento'].initial = Ativ.CodigoDocumento
        self.fields['Revisao'].initial = Ativ.Revisao
        self.fields['ResponsavelDocumento'].initial = Usuario.objects.filter(UsuarioLoginA1=UsuarioAtual)[0]
        self.fields['DataDocumento'].initial = date.today;

    def filename(self):
        return os.path.basename(self.ArquivoPDF.name)

class AutoVerificacaoForm(forms.ModelForm):
    Disciplinas = forms.ModelChoiceField(queryset=Disciplina.objects.order_by('Nome').all())
    TipoVerifica = forms.ModelChoiceField(queryset=TipoVerificacao.objects.order_by('Nome').all())

    class Meta:
        model = LVEVerificacao
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(AutoVerificacaoForm, self).__init__(*args, **kwargs)
        self.fields['Disciplinas'].label = "Disciplina:"
        self.fields['TipoVerifica'].label = "Tipo:"

class RelatoriosForm(forms.ModelForm):
    OSs = forms.ModelChoiceField(queryset=OrdemServico.objects.all())
    class Meta:
        model=ComentarioAtividade
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(RelatoriosForm, self).__init__(*args, **kwargs)
        self.fields['OSs'].label = "Selecione a OS:"

class NotasAtividadesForm(forms.ModelForm):
    OSs = forms.ModelChoiceField(queryset=OrdemServico.objects.all())
    class Meta:
        model=ComentarioAtividade
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(NotasAtividadesForm, self).__init__(*args, **kwargs)
        self.fields['OSs'].label = "Selecione a OS:"

class AdicionarUsuarioForm(forms.Form):
    Nome = forms.CharField(required=True, widget=forms.TextInput(attrs={'required': "required"}))
    Usuario = forms.CharField(required=True, widget=forms.TextInput(attrs={'required': "required"}))

    def __init__(self, *args, **kwargs):
        super(AdicionarUsuarioForm, self).__init__(*args, **kwargs)
        self.fields['Nome'].label = "Nome do Colaborador:"
        self.fields['Usuario'].label = "Usuário A1 do Colaborador:"
        self.fields['Nome'].widget.attrs['class'] = 'Larg250'
        self.fields['Usuario'].widget.attrs['class'] = 'Larg250'
        self.fields['Nome'].required = True
        self.fields['Usuario'].required = True