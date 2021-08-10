import json
import openpyxl
import os
import time
from datetime import date
from shutil import copyfile

from a1hub.models import TbServiceOrder
from dateutil.parser import parse
from django.core.files.storage import FileSystemStorage
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect
from django.views import View
from weba1.utils import verify_user  # IMPORTANTE PARA UPLOADS
from celery import shared_task


from .forms import *


# Create your views here.
##FUNCOES######
def RemoverAtividadeMTD(ID):
    AtividadeCad = Atividade.objects.get(id=ID)
    ArqsDeletar = Arquivos.objects.filter(Atividade=AtividadeCad)
    for arq in ArqsDeletar:
        arq.Arquivo.delete()
        arq.delete()
    ArqsIntDeletar = ArquivosIntegracao.objects.filter(Atividade=AtividadeCad)
    for arq in ArqsIntDeletar:
        arq.Arquivo.delete()
        arq.delete()
    DetsPreench = DetalhesPreenchimento.objects.filter(Atividade=AtividadeCad)
    for det in DetsPreench:
        PreenchimentoLVE.objects.filter(DetalhesPreenchimento=det).delete()
        det.delete()
    ComentarioAtividade.objects.filter(Atividade=AtividadeCad).delete()
    Hold.objects.filter(Atividade=AtividadeCad).delete()
    ProjetoReferencia.objects.filter(Atividade=AtividadeCad).delete()
    Verificacao.objects.filter(Atividade=AtividadeCad).delete()
    ItensInt = ItemIntegracao.objects.filter(Atividade=AtividadeCad)
    for item in ItensInt:
        item.AnexoComentario.delete()
        item.delete()
    Integracao.objects.filter(Atividade=AtividadeCad).delete()
    Calculo.objects.filter(Atividade=AtividadeCad).delete()
    ConceitoEstudo.objects.filter(Atividade=AtividadeCad).delete()
    Modelo.objects.filter(Atividade=AtividadeCad).delete()
    Documento.objects.filter(Atividade=AtividadeCad).delete()

    folder = "//carvalho/eng/APL/CIVIL/A1CIV/ArquivosAtividades/" + str(AtividadeCad.id) + "/"
    AtividadeCad.delete()
    fs = FileSystemStorage(location=folder)
    dir_list = []
    for root, dirs, files in os.walk(folder):
        dir_list.append(root)
    for root in dir_list[::-1]:
        if not os.listdir(root):
            os.rmdir(root)


def is_valid_date(date):
    if date:
        try:
            parse(date)
            return True
        except:
            return False
    return False


#####

class ListaAtividades(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, requests):
        context = {}
        context["OSs"] = OrdemServico.objects.all()
        return render(requests, 'civil/ListaDeAtividades.html', context)


class GerenciarOrdensDeServico(View):
    @verify_user(tool='A1CIVGerenciamento')
    def get(self, requests):
        context = {}
        context["OSs"] = OrdemServico.objects.all()
        return render(requests, 'civil/GerenciarOrdensDeServico.html', context)


class AdicionarOrdemDeServico(View):
    @verify_user(tool='A1CIVGerenciamento')
    def get(self, request):

        form = AdicionarOrdemDeServicoForm()
        context = {}
        context["OSA1HUB"] = TbServiceOrder.objects.filter(tb_so_status__contains="Ativo").order_by('-tb_so_num')
        context['form'] = form
        context['TituloPg'] = "Adicionar Ordem de Serviço"
        return render(request, 'civil/AdicionarOrdemDeServico.html', context)

    @verify_user(tool='A1CIVGerenciamento')
    def post(self, request):
        form = AdicionarOrdemDeServicoForm(request.POST or None)
        print(form.is_valid())
        if form.is_valid():
            Os = OrdemServico()
            IDA1HUB = request.POST.get('SelectOSA1HUB')
            Os.IDA1HUB = TbServiceOrder.objects.get(tb_so_id=IDA1HUB)
            Os.DataFinalPlanejamento = form.cleaned_data['DataFinalPlanejamento']
            Os.save()
            return redirect('GerenciarOrdensDeServico')
        else:
            context = {}
            context['form'] = form
            context['TituloPg'] = "Adicionar Ordem de Serviço"
            return render(request, 'civil/AdicionarOrdemDeServico.html', context)


class ApagarOrdemDeServico(View):
    @verify_user(tool='A1CIVGerenciamento')
    def get(self, request, IDUSRCIV):
        OSSelecionada = OrdemServico.objects.filter(id=IDUSRCIV)[0]
        if (Atividade.objects.filter(OS=OSSelecionada).count() > 0):
            erroaviso = "Não é possível remover {OsName} pois existem atividades cadastradas nela".format(
                OsName=OSSelecionada.OS)
            context = {}
            context["OSs"] = OrdemServico.objects.all()
            context["AvisoErro"] = erroaviso
            return render(request, 'civil/GerenciarOrdensDeServico.html', context)
        else:
            OrdemServico.objects.filter(id=IDUSRCIV).delete()
            return redirect('GerenciarOrdensDeServico')


class EditarOrdemDeServico(View):
    @verify_user(tool='A1CIVGerenciamento')
    def get(self, request, IDUSR=None):
        context = {}
        OSSelecionada = OrdemServico.objects.filter(id=IDUSR)[0]
        form = AdicionarOrdemDeServicoForm(request.POST or None, instance=OSSelecionada)
        context["OSA1HUB"] = TbServiceOrder.objects.filter(tb_so_status__contains="Ativo").order_by('-tb_so_num')
        context['form'] = form
        context['TituloPg'] = "Editar Ordem de Serviço"
        context['IDOS'] = OSSelecionada.IDA1HUB.tb_so_id
        return render(request, 'civil/AdicionarOrdemDeServico.html', context)

    @verify_user(tool='A1CIVGerenciamento')
    def post(self, request, IDUSR=None):
        form = AdicionarOrdemDeServicoForm(request.POST or None)
        if form.is_valid():
            Os = OrdemServico.objects.filter(id=IDUSR)[0]
            IDA1HUB = request.POST.get('SelectOSA1HUB')
            Os.IDA1HUB = TbServiceOrder.objects.get(tb_so_id=IDA1HUB)
            Os.DataFinalPlanejamento = form.cleaned_data['DataFinalPlanejamento']
            Os.save()
            return redirect('GerenciarOrdensDeServico')
        else:
            context = {}
            context['form'] = form
            context['TituloPg'] = "Editar Ordem de Serviço"
            return render(request, 'civil/AdicionarOrdemDeServico.html', context)


class CadastrarAtividade(View):
    @verify_user(tool='A1CIVCadastrarAtividade')
    def post(self, request):
        form = CadastroAtividadeForm(request.POST or None)
        if form.is_valid():
            Ativd = Atividade()
            Ativd.OS = form.cleaned_data['OS']
            Ativd.Disciplina = form.cleaned_data['Disciplina']
            Ativd.Status = form.cleaned_data['Status']
            Ativd.Finalidade = form.cleaned_data['Finalidade']
            Ativd.Descricao = form.cleaned_data['Descricao']
            Ativd.CodigoDocumento = form.cleaned_data['CodigoDocumento']
            Ativd.Revisao = form.cleaned_data['Revisao']
            Ativd.QtdDesenhos = form.cleaned_data['QtdDesenhos']
            Ativd.Tag = form.cleaned_data['Tag']
            Ativd.ComentarioCliente = form.cleaned_data['ComentarioCliente']
            Ativd.StatusPDMSEngVolumetrica = form.cleaned_data['StatusPDMSEngVolumetrica']
            Ativd.AreaCorrespondente = form.cleaned_data['AreaCorrespondente']
            Ativd.TipoDocumento = form.cleaned_data['TipoDocumento']
            Ativd.ResponsavelEmissao = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelEmissaoFrm'])[
                0].UsuarioLoginA1
            if (form.cleaned_data['DataPrazoEmissao']):
                Ativd.DataPrazoEmissao = form.cleaned_data['DataPrazoEmissao']

            Ativd.save()
            DataEstudo = form.cleaned_data['DataEstudo']
            DataCalculo = form.cleaned_data['DataCalculo']
            DataModelagem = form.cleaned_data['DataModelagem']
            DataDocumento = form.cleaned_data['DataDocumento']
            DataIntegracao = form.cleaned_data['DataPrazoIntegracao']

            CriarEstudo(Ativd, DataEstudo, form)
            CriarCalculo(Ativd, DataCalculo, form)
            CriarModeloEVerificacao(Ativd, DataModelagem, form)
            CriarDocumentoEVerificacao(Ativd, DataDocumento, form)
            CriarIntegracao(Ativd, DataIntegracao, form)

            return redirect("CadastrarAtividade")
        else:
            context = {'form': form}
            try:
                msg = form.errors['__all__'][0]
            except:
                msg = "Não foi possivel fazer a inserção, houve um problema"

            context['error'] = msg
            return render(request, 'civil/CadastrarAtividade.html', context)

    @verify_user(tool='A1CIVCadastrarAtividade')
    def get(self, request):
        user_info = request.session.get('user_info')
        form = CadastroAtividadeForm()
        context = {}
        context['form'] = form
        return render(request, 'civil/CadastrarAtividade.html', context)


def CriarIntegracao(Ativd, DataIntegracao, form):
    Integracoes = Integracao.objects.filter(Atividade=Ativd)
    if (DataIntegracao):
        if (len(Integracoes) == 0):
            Inte = Integracao()
            Inte.Atividade = Ativd
            Inte.DataPrazoIntegracao = DataIntegracao
            Inte.OS = form.cleaned_data['OS']
            Inte.DataCadastro = date.today()
            if (form.cleaned_data['ResponsavelIntegracao']):
                Inte.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelIntegracao'])[
                    0].UsuarioLoginA1
            Inte.save()
        else:
            for Etp in Integracoes:
                Etp.DataPrazoIntegracao = DataIntegracao
                if (form.cleaned_data['ResponsavelIntegracao']):
                    Etp.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelIntegracao'])[
                        0].UsuarioLoginA1
                Etp.save()
    else:
        if (len(Integracoes) > 0):
            Integracao.objects.filter(Atividade=Ativd).delete()


def CriarDocumentoEVerificacao(Ativd, DataDocumento, form):
    Documentos = Documento.objects.filter(Atividade=Ativd)
    Verificacoes = Verificacao.objects.filter(Atividade=Ativd)
    if (DataDocumento):
        if (len(Documentos) == 0):
            DocNIniciado = StatusDocumento.objects.filter(Progresso=0)[0]
            Doc = Documento()
            Doc.Status = DocNIniciado
            Doc.Atividade = Ativd
            Doc.DataPlanejamentoInterno = DataDocumento
            Doc.OS = form.cleaned_data['OS']
            Doc.DataNaoIniciado = date.today()
            if (form.cleaned_data['ResponsavelDocumento']):
                Doc.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelDocumento'])[
                    0].UsuarioLoginA1
                Doc.ResponsavelNaoIniciado = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelDocumento'])[
                    0].UsuarioLoginA1
            Doc.save()

            Verificacac = Verificacao()
            VerifNIniciado = StatusVerificacao.objects.filter(Progresso=0)[0]
            Verificacac.Status = VerifNIniciado
            Verificacac.Documento = Doc
            Verificacac.DataNaoIniciado = date.today()
            if (form.cleaned_data['ResponsavelVerificacao']):
                Verificacac.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelVerificacao'])[
                    0].UsuarioLoginA1
                Verificacac.ResponsavelNaoIniciado = \
                    Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelVerificacao'])[0].UsuarioLoginA1
            if (form.cleaned_data['DataVerificacao']):
                Verificacac.DataPlanejamentoInterno = form.cleaned_data['DataVerificacao']
            else:
                Verificacac.DataPlanejamentoInterno = DataDocumento
            Verificacac.OS = form.cleaned_data['OS']
            Verificacac.Atividade = Ativd
            Verificacac.save()
        else:
            for Etp in Documentos:
                Etp.DataPlanejamentoInterno = DataDocumento
                if (form.cleaned_data['ResponsavelDocumento']):
                    Etp.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelDocumento'])[
                        0].UsuarioLoginA1
                Etp.save()
                for EtpVer in Verificacoes:
                    if (EtpVer.Documento):
                        if (form.cleaned_data['DataVerificacao']):
                            EtpVer.DataPlanejamentoInterno = form.cleaned_data['DataVerificacao']
                        else:
                            EtpVer.DataPlanejamentoInterno = DataDocumento
                        if (form.cleaned_data['ResponsavelVerificacao']):
                            EtpVer.Responsavel = \
                                Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelVerificacao'])[
                                    0].UsuarioLoginA1
                        EtpVer.save()
    else:
        if (len(Verificacoes) > 0):
            Verificacao.objects.filter(Atividade=Ativd, Documento__isnull=False).delete()
        if (len(Documentos) > 0):
            Documento.objects.filter(Atividade=Ativd).delete()


def CriarModeloEVerificacao(Ativd, DataModelagem, form):
    Modelos = Modelo.objects.filter(Atividade=Ativd)
    Verificacoes = Verificacao.objects.filter(Atividade=Ativd)
    if (DataModelagem):
        if (len(Modelos) == 0):
            ModNIniciado = StatusModelo.objects.filter(Progresso=0)[0]
            Mod = Modelo()
            Mod.Status = ModNIniciado
            Mod.Atividade = Ativd
            Mod.DataPlanejamentoInterno = DataModelagem
            Mod.OS = form.cleaned_data['OS']
            Mod.DataNaoIniciado = date.today()
            if (form.cleaned_data['ResponsavelModelagem']):
                Mod.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelModelagem'])[
                    0].UsuarioLoginA1
                Mod.ResponsavelNaoIniciado = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelModelagem'])[
                    0].UsuarioLoginA1
            Mod.save()
            Verificacac = Verificacao()
            VerifNIniciado = StatusVerificacao.objects.filter(Progresso=0)[0]
            Verificacac.Status = VerifNIniciado
            Verificacac.Modelo = Mod
            Verificacac.DataNaoIniciado = date.today()
            if (form.cleaned_data['ResponsavelVerificacao']):
                Verificacac.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelVerificacao'])[
                    0].UsuarioLoginA1
                Verificacac.ResponsavelNaoIniciado = \
                    Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelVerificacao'])[0].UsuarioLoginA1
            if (form.cleaned_data['DataVerificacao']):
                Verificacac.DataPlanejamentoInterno = form.cleaned_data['DataVerificacao']
            else:
                Verificacac.DataPlanejamentoInterno = DataModelagem
            Verificacac.OS = form.cleaned_data['OS']
            Verificacac.Atividade = Ativd
            Verificacac.save()
        else:
            for Etp in Modelos:
                Etp.DataPlanejamentoInterno = DataModelagem
                if (form.cleaned_data['ResponsavelModelagem']):
                    Etp.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelModelagem'])[
                        0].UsuarioLoginA1
                Etp.save()
                for EtpVer in Verificacoes:
                    if (EtpVer.Modelo):
                        if (form.cleaned_data['DataVerificacao']):
                            EtpVer.DataPlanejamentoInterno = form.cleaned_data['DataVerificacao']
                        else:
                            EtpVer.DataPlanejamentoInterno = DataModelagem
                        if (form.cleaned_data['ResponsavelVerificacao']):
                            EtpVer.Responsavel = \
                                Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelVerificacao'])[
                                    0].UsuarioLoginA1
                        EtpVer.save()
    else:
        if (len(Verificacoes) > 0):
            Verificacao.objects.filter(Atividade=Ativd, Modelo__isnull=False).delete()
        if (len(Modelos) > 0):
            Modelo.objects.filter(Atividade=Ativd).delete()


def CriarCalculo(Ativd, DataCalculo, form):
    Calculos = Calculo.objects.filter(Atividade=Ativd)
    if (DataCalculo):
        if (len(Calculos) == 0):
            CalculoNIniciado = StatusCalculo.objects.filter(Progresso=0)[0]
            Calc = Calculo()
            Calc.Status = CalculoNIniciado
            Calc.Atividade = Ativd
            Calc.DataPlanejamentoInterno = DataCalculo
            Calc.OS = form.cleaned_data['OS']
            Calc.DataNaoIniciado = date.today()
            if (form.cleaned_data['ResponsavelCalculo']):
                Calc.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelCalculo'])[
                    0].UsuarioLoginA1
                Calc.ResponsavelNaoIniciado = \
                    Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelEstudo'])[0].UsuarioLoginA1
            Calc.save()
        else:
            for Etp in Calculos:
                Etp.DataPlanejamentoInterno = DataCalculo
                if (form.cleaned_data['ResponsavelCalculo']):
                    Etp.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelCalculo'])[
                        0].UsuarioLoginA1
                Etp.save()
    else:
        if (len(Calculos) > 0):
            Calculo.objects.filter(Atividade=Ativd).delete()


def CriarEstudo(Ativd, DataEstudo, form):
    Estudos = ConceitoEstudo.objects.filter(Atividade=Ativd)
    if (DataEstudo):
        if (len(Estudos) == 0):
            EstudoNIniciado = StatusConceitoEstudo.objects.filter(Progresso=0)[0]
            ConceitoEst = ConceitoEstudo()
            ConceitoEst.Status = EstudoNIniciado
            ConceitoEst.Atividade = Ativd
            ConceitoEst.DataNaoIniciado = date.today()
            ConceitoEst.DataPlanejamentoInterno = DataEstudo
            ConceitoEst.OS = form.cleaned_data['OS']
            if (form.cleaned_data['ResponsavelEstudo']):
                ConceitoEst.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelEstudo'])[
                    0].UsuarioLoginA1
                ConceitoEst.ResponsavelNaoIniciado = \
                    Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelEstudo'])[0].UsuarioLoginA1
            ConceitoEst.save()
        else:
            for Est in Estudos:
                Est.DataPlanejamentoInterno = DataEstudo
                if (form.cleaned_data['ResponsavelEstudo']):
                    Est.Responsavel = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelEstudo'])[
                        0].UsuarioLoginA1
                Est.save()

    else:
        if (len(Estudos) > 0):
            ConceitoEstudo.objects.filter(Atividade=Ativd).delete()


class DetalhesAtividade(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, ID=None):
        context = {}
        AtividadeSelecionada = Atividade.objects.filter(id=ID)[0]
        context["IDAtividade"] = AtividadeSelecionada
        FormProjReferencia = ProjetoReferenciaForm()
        context["FormProjReferencia"] = FormProjReferencia
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios
        HoldForm = HoldsForm()
        context["HoldForm"] = HoldForm
        Verif = Verificacao.objects.filter(Atividade=ID, Modelo__isnull=False).order_by('-DataCadastro').first()
        if Verif:
            context["IDVerificacaoModelo"] = Verif.id
        form = CadastroAtividadeForm(request.POST or None, instance=AtividadeSelecionada)
        context["form"] = form
        return render(request, 'civil/Atividades/DetalhesAtividade.html', context)


class CriarProjetoReferencia(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        context = request.session['user_info']
        Titulo = request.POST.get('Titulo')
        Descricao = request.POST.get('Descricao')
        AtividadeID = request.POST.get('AtividadeID')
        Nome = context["name"]
        response_data = {}
        AtividadeSelecionada = Atividade.objects.filter(id=AtividadeID)[0]
        post = ProjetoReferencia(Atividade=AtividadeSelecionada, Nome=Nome, Titulo=Titulo, Descricao=Descricao)
        post.save()
        response_data['result'] = 'Create post successful!'
        response_data['postpk'] = post.pk
        response_data['text'] = post.Titulo

        return HttpResponse(
            json.dumps(response_data),
            content_type="application/json"
        )


class CriarComentario(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        context = request.session['user_info']
        Comentario = request.POST.get('Comentario')
        AtividadeID = request.POST.get('AtividadeID')
        Nome = context["name"]
        Origem = request.POST.get('Origem')
        response_data = {}
        AtividadeSelecionada = Atividade.objects.filter(id=AtividadeID)[0]
        post = ComentarioAtividade(Atividade=AtividadeSelecionada, ResponsavelComentario=Nome,
                                   Comentario=Comentario)
        if (Origem):
            post.TipoComentario = Origem
        post.save()
        response_data['result'] = 'Create post successful!'
        response_data['postpk'] = post.pk
        return HttpResponse(
            json.dumps(response_data),
            content_type="application/json"
        )


class ApagarProjetoReferencia(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        IDProjReferencia = request.POST.get('ID')
        response_data = {}
        ProjetoReferencia.objects.filter(id=IDProjReferencia).delete()
        response_data['result'] = 'Create post successful!'
        response_data['text'] = IDProjReferencia
        return HttpResponse(
            json.dumps(response_data),
            content_type="application/json"
        )


class ApagarComentario(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        IDProjReferencia = request.POST.get('ID')
        response_data = {}
        ComentarioAtividade.objects.filter(id=IDProjReferencia).delete()
        response_data['result'] = 'Create post successful!'
        response_data['text'] = IDProjReferencia
        return HttpResponse(
            json.dumps(response_data),
            content_type="application/json"
        )


class CriarHold(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        context = request.session['user_info']
        if request.method == 'POST':
            Comentarios = request.POST.get('Comentarios')
            AtividadeID = request.POST.get('AtividadeID')
            TituloHold = request.POST.get('TituloHold')
            Nome = context["name"]
            response_data = {}
            AtividadeSelecionada = Atividade.objects.filter(id=AtividadeID)[0]
            print(AtividadeSelecionada)
            post = Hold(Atividade=AtividadeSelecionada, ResponsavelHold=Nome, Comentarios=Comentarios,
                        TituloHold=TituloHold)
            post.save()
            response_data['result'] = 'Create post successful!'
            response_data['postpk'] = post.pk

            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )


class EditarHold(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        context = request.session['user_info']
        if request.method == 'POST':
            Comentarios = request.POST.get('Comentarios')
            IdHold = request.POST.get('IdHold')
            ComentariosEmitidoComHold = request.POST.get('ComentariosEmitidoComHold')
            ComentariosHoldResolvido = request.POST.get('ComentariosHoldResolvido')
            TituloHold = request.POST.get('TituloHold')
            Nome = context["name"]
            response_data = {}
            HoldSelecionado = Hold.objects.filter(id=IdHold)[0]
            if (Comentarios != '|&%Não%&|'):
                HoldSelecionado.Comentarios = Comentarios
                HoldSelecionado.DataHold = date.today()
                HoldSelecionado.ResponsavelHold = Nome
            if (ComentariosEmitidoComHold != '|&%Não%&|'):
                HoldSelecionado.ComentariosEmitidoComHold = ComentariosEmitidoComHold
                HoldSelecionado.DataEmitidoComHold = date.today()
                HoldSelecionado.ResponsavelEmitidoComHold = Nome
            if (ComentariosHoldResolvido != '|&%Não%&|'):
                HoldSelecionado.ComentariosHoldResolvido = ComentariosHoldResolvido
                HoldSelecionado.DataHoldResolvido = date.today()
                HoldSelecionado.ResponsavelHoldResolvido = Nome
            if (TituloHold != '|&%Não%&|'):
                HoldSelecionado.TituloHold = TituloHold
                HoldSelecionado.DataHold = date.today()
                HoldSelecionado.ResponsavelHold = Nome

            HoldSelecionado.save()

            response_data['result'] = 'Create post successful!'
            response_data['postpk'] = HoldSelecionado.pk

            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )


class ApagarHold(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        IDHold = request.POST.get('ID')
        response_data = {}
        Hold.objects.filter(id=IDHold).delete()
        response_data['result'] = 'Create post successful!'
        response_data['text'] = IDHold
        return HttpResponse(
            json.dumps(response_data),
            content_type="application/json"
        )


class Estudo(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, IDEst=None):
        context = {}
        context["UserA1"] = request.session['user_info']["username"]
        ConceitoEstudoRet = ConceitoEstudo.objects.filter(id=IDEst)[0]
        ConcEstudoForm = ConceitoEstudoForm(instance=ConceitoEstudoRet)
        ConcEstudoForm.getData(ConceitoEstudoRet.Atividade.id, IDEst, context["UserA1"])
        context["ConceitoEstudoForm"] = ConcEstudoForm
        AtividadeSelecionada = ConceitoEstudoRet.Atividade
        context["IDAtividade"] = AtividadeSelecionada
        context["IDEstudo"] = IDEst
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios
        return render(request, 'civil/Atividades/Estudo.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, request, IDEst=None):
        if (request.POST.get('IDEstudo') and request.POST.get('IDStatus') and request.POST.get(
                'IDPessoa') and request.POST.get('DataOp')):
            IDEstudo = request.POST.get('IDEstudo')
            IDStatus = request.POST.get('IDStatus')
            NomePessoa = request.POST.get('IDPessoa')
            Data = request.POST.get('DataOp')
            ConceitoEstudoRet = ConceitoEstudo.objects.filter(id=IDEstudo)[0]
            stat = StatusConceitoEstudo.objects.filter(id=IDStatus)[0]
            ConceitoEstudoRet.Status = stat
            if (stat.NomeStatus == "Concluído"):
                ConceitoEstudoRet.DataConclusao = Data
                ConceitoEstudoRet.ResponsavelConcluido = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            elif (stat.NomeStatus == "Não Iniciado"):
                ConceitoEstudoRet.DataNaoIniciado = Data
                ConceitoEstudoRet.ResponsavelNaoIniciado = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                ConceitoEstudoRet.DataConclusao = None
            elif (stat.NomeStatus == "Em Andamento"):
                ConceitoEstudoRet.DataEmAndamento = Data
                ConceitoEstudoRet.ResponsavelEmAndamento = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                ConceitoEstudoRet.DataConclusao = None
            elif (stat.NomeStatus == "Em Revisão"):
                ConceitoEstudoRet.DataEmRevisao = Data
                ConceitoEstudoRet.ResponsavelEmRevisao = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                ConceitoEstudoRet.DataConclusao = None
            else:
                ConceitoEstudoRet.DataConclusao = None
            ConceitoEstudoRet.save()

        return redirect('Estudo', IDEst=IDEst)


class EmissaoView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, IDAtividade=None):
        context = {}
        context["UserA1"] = request.session['user_info']["username"]
        Ativ = Atividade.objects.get(id=IDAtividade)
        EmissaoFrm = EmissaoForm(instance=Ativ)
        context["EmissaoForm"] = EmissaoFrm
        context["IDAtividade"] = Ativ
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios
        return render(request, 'civil/Atividades/Emissao.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, request, IDAtividade=None):
        if (request.POST.get('IDAtividade') and request.POST.get('IDStatus')):
            IDAtividade = request.POST.get('IDAtividade')
            IDStatus = request.POST.get('IDStatus')
            AtividadeRet = Atividade.objects.filter(id=IDAtividade)[0]
            stat = StatusEmissao.objects.filter(id=IDStatus)[0]
            AtividadeRet.StatusEmissao = stat
            if (stat.NomeStatus == "Emitido"):
                dataEmissao = request.POST.get('DataEmissao')
                NumeroGR = request.POST.get('NumeroGR')
                AtividadeRet.DataEmitido = dataEmissao
                AtividadeRet.NumeroGR = NumeroGR
            else:
                AtividadeRet.DataEmitido = None
                AtividadeRet.NumeroGR = None
            AtividadeRet.save()
        return redirect('Emissao', IDAtividade=IDAtividade)


class CalculoView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, IDCalculo=None):
        context = {}
        context["UserA1"] = request.session['user_info']["username"]
        CalculoRetr = Calculo.objects.filter(id=IDCalculo)[0]
        CalculoFrm = CalculoForm(instance=CalculoRetr)
        CalculoFrm.getData(CalculoRetr.Atividade.id, IDCalculo, context["UserA1"])
        context["CalculoForm"] = CalculoFrm
        AtividadeSelecionada = CalculoRetr.Atividade
        context["IDAtividade"] = AtividadeSelecionada
        context["IDCalculo"] = IDCalculo
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios
        return render(request, 'civil/Atividades/Calculo.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, request, IDCalculo=None):
        if (request.POST.get('IDCalculo') and request.POST.get('IDStatus') and request.POST.get(
                'IDPessoa') and request.POST.get('DataOp')):
            IDCalculo = request.POST.get('IDCalculo')
            IDStatus = request.POST.get('IDStatus')
            NomePessoa = request.POST.get('IDPessoa')
            Data = request.POST.get('DataOp')
            CalculoRet = Calculo.objects.filter(id=IDCalculo)[0]
            stat = StatusCalculo.objects.filter(id=IDStatus)[0]
            CalculoRet.Status = stat
            # CalculoRet.Responsavel = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            if (stat.NomeStatus == "Concluído"):
                CalculoRet.DataConclusao = Data
                CalculoRet.ResponsavelConcluido = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            elif (stat.NomeStatus == "Não Iniciado"):
                CalculoRet.DataNaoIniciado = Data
                CalculoRet.ResponsavelNaoIniciado = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                CalculoRet.DataConclusao = None
            elif (stat.NomeStatus == "Em Andamento"):
                CalculoRet.DataEmAndamento = Data
                CalculoRet.ResponsavelEmAndamento = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                CalculoRet.DataConclusao = None
            elif (stat.NomeStatus == "Em Revisão"):
                CalculoRet.DataEmRevisao = Data
                CalculoRet.ResponsavelEmRevisao = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                CalculoRet.DataConclusao = None
            else:
                CalculoRet.DataConclusao = None
            CalculoRet.save()

        return redirect('Calculo', IDCalculo=IDCalculo)


class ModeloView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, IDModelo=None):
        context = {}
        context["UserA1"] = request.session['user_info']["username"]
        ModeloRetr = Modelo.objects.filter(id=IDModelo)[0]
        ModeloFrm = ModeloForm(instance=ModeloRetr)
        ModeloFrm.getData(ModeloRetr.Atividade.id, IDModelo, context["UserA1"])
        context["ModeloForm"] = ModeloFrm
        AtividadeSelecionada = ModeloRetr.Atividade
        context["IDAtividade"] = AtividadeSelecionada
        context["IDModelo"] = IDModelo
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios
        return render(request, 'civil/Atividades/Modelo.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, request, IDModelo=None):
        context = {}
        context["UserA1"] = request.session['user_info']["username"]
        if (request.POST.get('IDModelo') and request.POST.get('IDStatus') and request.POST.get(
                'IDPessoa') and request.POST.get('DataOp')):
            IDModelo = request.POST.get('IDModelo')
            IDStatus = request.POST.get('IDStatus')
            NomePessoa = request.POST.get('IDPessoa')
            Data = request.POST.get('DataOp')
            ModeloRetr = Modelo.objects.filter(id=IDModelo)[0]
            stat = StatusModelo.objects.filter(id=IDStatus)[0]
            ModeloRetr.Status = stat
            # ModeloRetr.Responsavel = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            if (stat.NomeStatus == "Concluído"):
                ModeloRetr.DataConclusao = Data
                ModeloRetr.ResponsavelConcluido = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            elif (stat.NomeStatus == "Não Iniciado"):
                ModeloRetr.DataNaoIniciado = Data
                ModeloRetr.ResponsavelNaoIniciado = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                ModeloRetr.DataConclusao = None
            elif (stat.NomeStatus == "Em Andamento"):
                ModeloRetr.DataEmAndamento = Data
                ModeloRetr.ResponsavelEmAndamento = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                ModeloRetr.DataConclusao = None
            elif (stat.NomeStatus == "Em Revisão"):
                ModeloRetr.DataEmRevisao = Data
                ModeloRetr.ResponsavelEmRevisao = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                ModeloRetr.DataConclusao = None
            else:
                ModeloRetr.DataConclusao = None
            ModeloRetr.save()

        return redirect('Modelo', IDModelo=IDModelo)


class VerificacaoModeloView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, Funcao=None, IDVerificacao=None):
        context = {}
        context["UserA1"] = request.session['user_info']["username"]
        DetPreenchimento = DetalhesPreenchimento.objects.filter(Verificacao=IDVerificacao).first()
        VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
        VerificacaoFrm = VerificacaoForm(instance=VerificacaoRetr)
        VerificacaoFrm.getData(VerificacaoRetr.Atividade.id, IDVerificacao, context["UserA1"])
        context["VerificacaoForm"] = VerificacaoFrm
        AtividadeSelecionada = VerificacaoRetr.Atividade
        context["IDAtividade"] = AtividadeSelecionada
        context["IDVerificacao"] = IDVerificacao
        context["IDModelo"] = VerificacaoRetr.Modelo.id
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios
        if (Funcao == "Correcao"):
            return render(request, 'civil/Atividades/CorrecaoModelo.html', context)
        if (Funcao == "VerificacaoCorrecao"):
            return render(request, 'civil/Atividades/VerificacaoCorrecaoModelo.html', context)
        else:
            return render(request, 'civil/Atividades/VerificacaoModelo.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, request, Correcao=None, IDVerificacao=None):
        if (request.POST.get('IDVerificacao') and request.POST.get('IDStatus') and request.POST.get(
                'IDPessoa') and request.POST.get('DataOp')):
            IDVerificacao = request.POST.get('IDVerificacao')
            IDPreenchimento = request.POST.get('IDPreenchimento')
            # DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
            IDStatus = request.POST.get('IDStatus')
            NomePessoa = request.POST.get('IDPessoa')
            Data = request.POST.get('DataOp')
            VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
            stat = StatusVerificacao.objects.filter(id=IDStatus)[0]
            VerificacaoRetr.Status = stat
            # VerificacaoRetr.Responsavel = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            if (stat.NomeStatus == "Correção Aprovada"):
                VerificacaoRetr.DataConclusao = Data
                VerificacaoRetr.DataCorrecaoAprovada = Data
                VerificacaoRetr.ResponsavelConcluido = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                VerificacaoRetr.ResponsavelCorrecaoAprovada = Usuario.objects.filter(Nome=NomePessoa)[
                    0].UsuarioLoginA1
            elif (stat.NomeStatus == "Correção Reprovada"):
                VerificacaoRetr.DataCorrecaoReprovada = Data
                VerificacaoRetr.ResponsavelCorrecaoReprovada = Usuario.objects.filter(Nome=NomePessoa)[
                    0].UsuarioLoginA1
                VerificacaoRetr.DataConclusao = None
            elif (stat.NomeStatus == "Não Iniciada"):
                VerificacaoRetr.DataNaoIniciado = Data
                VerificacaoRetr.ResponsavelNaoIniciado = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                VerificacaoRetr.DataConclusao = None
            elif (stat.NomeStatus == "Verificado"):
                VerificacaoRetr.DataVerificado = Data
                VerificacaoRetr.ResponsavelVerificado = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                VerificacaoRetr.DataConclusao = None
            elif (stat.NomeStatus == "Corrigido"):
                VerificacaoRetr.DataCorrigido = Data
                VerificacaoRetr.ResponsavelCorrigido = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                VerificacaoRetr.DataConclusao = None
            else:
                VerificacaoRetr.DataConclusao = None

            # if (stat.NomeStatus == "Verificado"):
            #     DetPreenchimento.DataVerificacao = Data
            #
            # if (stat.NomeStatus == "Corrigido"):
            #     DetPreenchimento.DataCorrecao = Data
            #
            # if (stat.NomeStatus == "Correção Reprovada"):
            #     DetPreenchimento.DataCorrecaoVerificacao = Data
            # DetPreenchimento.save()
            VerificacaoRetr.save()
        form = VerificacaoForm(request.POST or None)
        if (form.is_valid()):
            if request.method == 'POST' and 'ArquivoPDF' in request.FILES:
                if (request.FILES):
                    IDPreenchimento = request.POST.get('IDPreenchimento')
                    file_in_memory = request.FILES['ArquivoPDF']
                    VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
                    DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
                    if (DetPreenchimento.PDFVerificacao):
                        DetPreenchimento.PDFVerificacao.delete()
                    DetPreenchimento.PDFVerificacao = file_in_memory
                    DetPreenchimento.NomeArquivo = file_in_memory.name
                    VerificacaoRetr.save()
                    DetPreenchimento.save()
                    # return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)
            if request.method == 'POST' and 'ArquivoPDFCorrecao' in request.FILES:
                if (request.FILES):
                    IDPreenchimento = request.POST.get('IDPreenchimento')
                    file_in_memory = request.FILES['ArquivoPDFCorrecao']
                    VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao).first()
                    DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
                    if (DetPreenchimento.PDFCorrecao):
                        DetPreenchimento.PDFCorrecao.delete()
                    DetPreenchimento.PDFCorrecao = file_in_memory
                    DetPreenchimento.NomeArquivoCorrecao = file_in_memory.name
                    VerificacaoRetr.save()
                    DetPreenchimento.save()
                    # return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)

            if request.method == 'POST' and 'ArquivoPDFCorrecaoVerificacao' in request.FILES:
                if (request.FILES):
                    IDPreenchimento = request.POST.get('IDPreenchimento')
                    file_in_memory = request.FILES['ArquivoPDFCorrecaoVerificacao']
                    VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao).first()
                    DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
                    if (DetPreenchimento.PDFVerificacaoDaCorrecao):
                        DetPreenchimento.PDFVerificacaoDaCorrecao.delete()
                    DetPreenchimento.PDFVerificacaoDaCorrecao = file_in_memory
                    DetPreenchimento.NomeArquivoVerificacaoCorrecao = file_in_memory.name
                    VerificacaoRetr.save()
                    DetPreenchimento.save()
                    # return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)

        return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)


class VerificacaoDocumentoView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, Funcao=None, IDVerificacao=None):
        context = {}
        context["UserA1"] = request.session['user_info']["username"]
        # DetPreenchimento = DetalhesPreenchimento.objects.filter(Verificacao=IDVerificacao).first()
        VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
        VerificacaoFrm = VerificacaoForm(instance=VerificacaoRetr)
        VerificacaoFrm.getData(VerificacaoRetr.Atividade.id, IDVerificacao, context["UserA1"])
        context["VerificacaoForm"] = VerificacaoFrm
        AtividadeSelecionada = VerificacaoRetr.Atividade
        context["IDAtividade"] = AtividadeSelecionada
        context["IDVerificacao"] = IDVerificacao
        context["IDDocumento"] = VerificacaoRetr.Documento.id
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios

        if (Funcao == "Correcao"):
            return render(request, 'civil/Atividades/CorrecaoDocumento.html', context)
        if (Funcao == "VerificacaoCorrecao"):
            return render(request, 'civil/Atividades/VerificacaoCorrecaoDocumento.html', context)
        else:
            return render(request, 'civil/Atividades/VerificacaoDocumento.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, request, Correcao=None, IDVerificacao=None):
        if (request.POST.get('IDVerificacao') and request.POST.get('IDStatus') and request.POST.get(
                'IDPessoa') and request.POST.get('DataOp')):
            IDVerificacao = request.POST.get('IDVerificacao')
            # IDPreenchimento = request.POST.get('IDPreenchimento')
            # DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
            IDStatus = request.POST.get('IDStatus')
            NomePessoa = request.POST.get('IDPessoa')
            Data = request.POST.get('DataOp')
            VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
            stat = StatusVerificacao.objects.filter(id=IDStatus)[0]
            VerificacaoRetr.Status = stat
            # VerificacaoRetr.Responsavel = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            if (stat.NomeStatus == "Correção Aprovada"):
                VerificacaoRetr.DataConclusao = Data
                VerificacaoRetr.DataCorrecaoAprovada = Data
                VerificacaoRetr.ResponsavelConcluido = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                VerificacaoRetr.ResponsavelCorrecaoAprovada = Usuario.objects.filter(Nome=NomePessoa)[
                    0].UsuarioLoginA1
            elif (stat.NomeStatus == "Correção Reprovada"):
                VerificacaoRetr.DataCorrecaoReprovada = Data
                VerificacaoRetr.ResponsavelCorrecaoReprovada = Usuario.objects.filter(Nome=NomePessoa)[
                    0].UsuarioLoginA1
                VerificacaoRetr.DataConclusao = None
            elif (stat.NomeStatus == "Não Iniciada"):
                VerificacaoRetr.DataNaoIniciado = Data
                VerificacaoRetr.ResponsavelNaoIniciado = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                VerificacaoRetr.DataConclusao = None
            elif (stat.NomeStatus == "Verificado"):
                VerificacaoRetr.DataVerificado = Data
                VerificacaoRetr.ResponsavelVerificado = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                VerificacaoRetr.DataConclusao = None
            elif (stat.NomeStatus == "Corrigido"):
                VerificacaoRetr.DataCorrigido = Data
                VerificacaoRetr.ResponsavelCorrigido = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                VerificacaoRetr.DataConclusao = None
            else:
                VerificacaoRetr.DataConclusao = None

            # if (stat.NomeStatus == "Verificado"):
            # DetPreenchimento.DataVerificacao = Data

            # if (stat.NomeStatus == "Corrigido"):
            # DetPreenchimento.DataCorrecao = Data

            # if (stat.NomeStatus == "Correção Reprovada"):
            # DetPreenchimento.DataCorrecaoVerificacao = Data
            # DetPreenchimento.save()
            VerificacaoRetr.save()
        form = VerificacaoForm(request.POST or None)
        if (form.is_valid()):
            if request.method == 'POST' and 'ArquivoPDF' in request.FILES:
                if (request.FILES):
                    IDPreenchimento = request.POST.get('IDPreenchimento')
                    file_in_memory = request.FILES['ArquivoPDF']
                    VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
                    DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
                    if (DetPreenchimento.PDFVerificacao):
                        DetPreenchimento.PDFVerificacao.delete()
                    DetPreenchimento.PDFVerificacao = file_in_memory
                    DetPreenchimento.NomeArquivo = file_in_memory.name
                    VerificacaoRetr.save()
                    DetPreenchimento.save()
                    # return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)
            if request.method == 'POST' and 'ArquivoPDFCorrecao' in request.FILES:
                if (request.FILES):
                    IDPreenchimento = request.POST.get('IDPreenchimento')
                    file_in_memory = request.FILES['ArquivoPDFCorrecao']
                    VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao).first()
                    DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
                    if (DetPreenchimento.PDFCorrecao):
                        DetPreenchimento.PDFCorrecao.delete()
                    DetPreenchimento.PDFCorrecao = file_in_memory
                    DetPreenchimento.NomeArquivoCorrecao = file_in_memory.name
                    VerificacaoRetr.save()
                    DetPreenchimento.save()
                    # return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)

            if request.method == 'POST' and 'ArquivoPDFCorrecaoVerificacao' in request.FILES:
                if (request.FILES):
                    IDPreenchimento = request.POST.get('IDPreenchimento')
                    file_in_memory = request.FILES['ArquivoPDFCorrecaoVerificacao']
                    VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao).first()
                    DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
                    if (DetPreenchimento.PDFVerificacaoDaCorrecao):
                        DetPreenchimento.PDFVerificacaoDaCorrecao.delete()
                    DetPreenchimento.PDFVerificacaoDaCorrecao = file_in_memory
                    DetPreenchimento.NomeArquivoVerificacaoCorrecao = file_in_memory.name
                    VerificacaoRetr.save()
                    DetPreenchimento.save()
                    # return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)

        return redirect('VerificacaoDocumento', IDVerificacao=IDVerificacao)


class DocumentoView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, IDDocumento=None):
        context = {}
        context["UserA1"] = request.session['user_info']["username"]
        DocumentoRetr = Documento.objects.filter(id=IDDocumento)[0]
        DocumentoFrm = DocumentoForm(instance=DocumentoRetr)
        DocumentoFrm.getData(DocumentoRetr.Atividade.id, IDDocumento, context["UserA1"])
        context["DocumentoForm"] = DocumentoFrm
        AtividadeSelecionada = DocumentoRetr.Atividade
        context["IDAtividade"] = AtividadeSelecionada
        context["IDDocumento"] = IDDocumento
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios
        return render(request, 'civil/Atividades/Documento.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, request, IDDocumento=None):
        if (request.POST.get('IDDocumento') and request.POST.get('IDStatus') and request.POST.get(
                'IDPessoa') and request.POST.get('DataOp')):
            IDDocumento = request.POST.get('IDDocumento')
            IDStatus = request.POST.get('IDStatus')
            NomePessoa = request.POST.get('IDPessoa')
            Data = request.POST.get('DataOp')
            DocumentoRetr = Documento.objects.filter(id=IDDocumento)[0]
            stat = StatusDocumento.objects.filter(id=IDStatus)[0]
            DocumentoRetr.Status = stat
            # DocumentoRetr.Responsavel = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            if (stat.NomeStatus == "Concluído"):
                DocumentoRetr.DataConclusao = Data
                DocumentoRetr.ResponsavelConcluido = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
            elif (stat.NomeStatus == "Não Iniciado"):
                DocumentoRetr.DataNaoIniciado = Data
                DocumentoRetr.ResponsavelNaoIniciado = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                DocumentoRetr.DataConclusao = None
            elif (stat.NomeStatus == "Em Andamento"):
                DocumentoRetr.DataEmAndamento = Data
                DocumentoRetr.ResponsavelEmAndamento = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                DocumentoRetr.DataConclusao = None
            elif (stat.NomeStatus == "Em Revisão"):
                DocumentoRetr.DataEmRevisao = Data
                DocumentoRetr.ResponsavelEmRevisao = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
                DocumentoRetr.DataConclusao = None
            else:
                DocumentoRetr.DataConclusao = None
            DocumentoRetr.save()

        return redirect('Documento', IDDocumento=IDDocumento)


class RemoverAtividade(View):
    @verify_user(tool='A1CIVCadastrarAtividade')
    def post(self, request, ID=None):
        if request.is_ajax():
            RemoverAtividadeMTD(ID)
            response_data = {}
            response_data['result'] = 'Create post successful!'
            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )
from json import loads

class EditarAtividade(View):

    @verify_user(tool='A1CIVCadastrarAtividade')
    def post(self, request, ID=None):
        #form = CadastroAtividadeForm(request.POST or None)
        print(request.POST.get('info_data'))
        return redirect('DetalhesAtividade', ID=ID)
        '''
        if form.is_valid():
            Ativd = Atividade.objects.filter(id=ID)[0]
            Ativd.OS = form.cleaned_data['OS']
            Ativd.Disciplina = form.cleaned_data['Disciplina']
            Ativd.Status = form.cleaned_data['Status']
            Ativd.Finalidade = form.cleaned_data['Finalidade']
            Ativd.Descricao = form.cleaned_data['Descricao']
            Ativd.CodigoDocumento = form.cleaned_data['CodigoDocumento']
            Ativd.Revisao = form.cleaned_data['Revisao']
            Ativd.QtdDesenhos = form.cleaned_data['QtdDesenhos']
            Ativd.Tag = form.cleaned_data['Tag']
            Ativd.ComentarioCliente = form.cleaned_data['ComentarioCliente']
            Ativd.StatusPDMSEngVolumetrica = form.cleaned_data['StatusPDMSEngVolumetrica']
            Ativd.AreaCorrespondente = form.cleaned_data['AreaCorrespondente']
            Ativd.TipoDocumento = form.cleaned_data['TipoDocumento']
            if (form.cleaned_data['DataPrazoEmissao']):
                Ativd.DataPrazoEmissao = form.cleaned_data['DataPrazoEmissao']
            Ativd.ResponsavelEmissao = Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelEmissaoFrm'])[
                0].UsuarioLoginA1
            Ativd.save()

            DataEstudo = form.cleaned_data['DataEstudo']
            DataCalculo = form.cleaned_data['DataCalculo']
            DataModelagem = form.cleaned_data['DataModelagem']
            DataDocumento = form.cleaned_data['DataDocumento']
            DataIntegracao = form.cleaned_data['DataPrazoIntegracao']

            CriarEstudo(Ativd, DataEstudo, form)
            CriarCalculo(Ativd, DataCalculo, form)
            CriarModeloEVerificacao(Ativd, DataModelagem, form)
            CriarDocumentoEVerificacao(Ativd, DataDocumento, form)
            CriarIntegracao(Ativd, DataIntegracao, form)
            return redirect('DetalhesAtividade', ID=ID)
        else:
            context = request.session['user_info']
            # form = CadastroAtividadeForm(request.POST or None)
            context['form'] = form
            try:
                msg = form.errors['__all__'][0]
            except:
                msg = "Não foi possivel fazer a inserção, houve um problema"

            context['error'] = msg
            return render(request, 'civil/Atividades/EditarAtividade.html', context)'''

    @verify_user(tool='A1CIVCadastrarAtividade')
    def get(self, request, ID=None):
        form2 = {}
        AtividadeSelecionada = Atividade.objects.filter(id=ID)[0]
        form = CadastroAtividadeForm(request.POST or None, instance=AtividadeSelecionada)
        form.getDatas(ID)

        #Não há alteraçoes em ID, OS, CodigoDocumento, Revisao
        os_id = form.initial['OS']
        os_obj = OrdemServico.objects.get(id=os_id)
        form2['ID'] = ID
        form2['OS'] = os_obj.OS
        form2['CodigoDocumento'] = form.initial['CodigoDocumento']
        form2['Revisao'] = form.initial['Revisao']
        form2['Status'] = form.fields['Status']
        form2['QtdDesenhos'] = form.initial['QtdDesenhos']
        form2['Tag'] = form.initial['Tag']
        form2['ComentarioCliente'] = form.initial['ComentarioCliente']
        form2['StatusPDMSEngVolumetrica'] = form.initial['StatusPDMSEngVolumetrica']
        form2['StatusPDMSEngVolumetrica'] = form.initial['StatusPDMSEngVolumetrica']
        form2['AreaCorrespondente'] = form.initial['AreaCorrespondente']
        form2['Descricao'] = form.initial['Descricao']
        form2['TipoDocumento'] = form.fields['TipoDocumento']
        form2['Finalidade'] = form.fields['Finalidade']
        form2['StatusEmissao'] = form.fields['StatusEmissao']
        form2['ResponsavelEmissao'] = form.initial['ResponsavelEmissao']
        form2['DataPrazoEmissao'] = form.initial['DataPrazoEmissao']
        form2['DataEmitido'] = form.initial['DataEmitido']
        form2['NumeroGR'] = form.initial['NumeroGR']
        form2['StatusHold'] = form.initial['StatusHold']

        context = request.session['user_info']
        context['form'] = form
        context['form2'] = form2
        return render(request, 'civil/Atividades/EditarAtividade.html', context)


class GerenciarLVEVerificacao(View):
    @verify_user(tool='A1CIVGerenciamento')
    def get(self, requests):
        # user_info = verify_usert(requests)
        # context = PermissoesUser(user_info)
        context = {}
        form = AutoVerificacaoForm()
        context["form"] = form
        return render(requests, 'civil/LVEsVerificacao.html', context)

    @verify_user(tool='A1CIVGerenciamento')
    def post(self, requests):
        if (requests.POST.get('Disciplina') and requests.POST.get('TipoVerifica') and requests.POST.get(
                'Titulo') and requests.POST.get('NumeroDocumento')):
            DisciplinaReq = requests.POST.get('Disciplina')
            TipoVerificaReq = requests.POST.get('TipoVerifica')
            TituloReq = requests.POST.get('Titulo')
            NumeroDocumentoReq = requests.POST.get('NumeroDocumento')
            DisciplinaRet = Disciplina.objects.filter(Nome=DisciplinaReq)[0]
            TipoVerificacaoRet = TipoVerificacao.objects.filter(Nome=TipoVerificaReq)[0]
            if (requests.POST.get('Apagar')):
                IDAtualizar = requests.POST.get('IDAtualizar')
                LVE = LVEVerificacao.objects.filter(id=IDAtualizar)[0]
                ItemLVEVerificacao.objects.filter(LVEVerificacao=LVE).delete()
                LVEVerificacao.objects.filter(id=IDAtualizar).delete()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")
            elif (requests.POST.get('IDAtualizar')):
                IDAtualizar = requests.POST.get('IDAtualizar')
                LVE = LVEVerificacao(id=IDAtualizar)
                LVE.Disciplina = DisciplinaRet
                LVE.TipoVerificacao = TipoVerificacaoRet
                LVE.Titulo = TituloReq
                LVE.CodigoDocumento = NumeroDocumentoReq
                LVE.save()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(
                    json.dumps(response_data),
                    content_type="application/json"
                )
            else:
                NovaAutoVer = LVEVerificacao(Disciplina=DisciplinaRet, TipoVerificacao=TipoVerificacaoRet,
                                             Titulo=TituloReq, CodigoDocumento=NumeroDocumentoReq)
                NovaAutoVer.save()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(
                    json.dumps(response_data),
                    content_type="application/json"
                )
        else:
            response_data = {}
            response_data['result'] = 'Create post successful!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")


class LVEs(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, requests):
        context = {}
        return render(requests, 'civil/LVEs.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, requests):
        if requests.is_ajax():
            Itens = json.loads(requests.POST.get('Itens'))
            IDAtualizar = requests.POST.get('IDAtualizar')
            ItemLVEVerificacao.objects.filter(LVEVerificacao=IDAtualizar).delete()
            LVEVerificacaoSelecionada = LVEVerificacao.objects.filter(id=IDAtualizar)[0]
            for LVE in Itens:
                ItemAdd = ItemLVEVerificacao(Nome=LVE["Nome"], Grupo=LVE["Grupo"],
                                             LVEVerificacao=LVEVerificacaoSelecionada, PesoItem=LVE["Peso"],
                                             Selecao=LVE["Selecao"])
                ItemAdd.save()

            response_data = {}
            response_data['result'] = 'Create post successful!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")


class PreenchimentoLVEView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, requests):
        context = {}
        return render(requests, 'civil/LVEs.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, requests):
        if requests.is_ajax():
            if (requests.POST.get('Cadastrar')):
                IDLve = requests.POST.get('IDLve')
                IDPessoa = requests.POST.get('IDPessoa')
                IDAtividade = requests.POST.get('IDAtividade')
                IDCalculo = requests.POST.get('IDCalculo')
                IDModelo = requests.POST.get('IDModelo')
                IDDocumento = requests.POST.get('IDDocumento')
                LVEVerif = LVEVerificacao.objects.filter(id=IDLve).first()
                VerificacoesAtiv = None
                if (IDCalculo):
                    VerificacoesAtiv = Verificacao.objects.filter(Calculo=IDCalculo)
                elif (IDModelo):
                    VerificacoesAtiv = Verificacao.objects.filter(Modelo=IDModelo)
                elif (IDDocumento):
                    VerificacoesAtiv = Verificacao.objects.filter(Documento=IDDocumento)

                IDVerificacao = -1

                if (VerificacoesAtiv.count() > 0):
                    IDVerificacao = VerificacoesAtiv[0].id
                if (IDVerificacao == -1):
                    if (IDCalculo):
                        VerificacaoNova = Verificacao(Responsavel=Usuario.objects.filter(id=IDPessoa)[0].UsuarioLoginA1,
                                                      Status=
                                                      StatusVerificacao.objects.filter(NomeStatus="Não Iniciada")[0],
                                                      DataCadastro=date.today(),
                                                      Calculo=Calculo.objects.filter(id=IDCalculo)[0],
                                                      Atividade=Atividade.objects.filter(id=IDAtividade)[0])
                        VerificacaoNova.save()
                        IDVerificacao = VerificacaoNova.id
                    elif (IDModelo):
                        VerificacaoNova = Verificacao(Responsavel=Usuario.objects.filter(id=IDPessoa)[0].UsuarioLoginA1,
                                                      Status=
                                                      StatusVerificacao.objects.filter(NomeStatus="Não Iniciada")[0],
                                                      DataCadastro=date.today(),
                                                      Modelo=Modelo.objects.filter(id=IDModelo)[0],
                                                      Atividade=Atividade.objects.filter(id=IDAtividade)[0])
                        VerificacaoNova.save()
                        IDVerificacao = VerificacaoNova.id
                    elif (IDDocumento):
                        VerificacaoNova = Verificacao(Responsavel=Usuario.objects.filter(id=IDPessoa)[0].UsuarioLoginA1,
                                                      Status=
                                                      StatusVerificacao.objects.filter(NomeStatus="Não Iniciada")[0],
                                                      DataCadastro=date.today(),
                                                      Documento=Documento.objects.filter(id=IDDocumento)[0],
                                                      Atividade=Atividade.objects.filter(id=IDAtividade)[0])
                        VerificacaoNova.save()
                        IDVerificacao = VerificacaoNova.id

                Verifica = Verificacao.objects.filter(id=IDVerificacao)[0]

                DetalhesPreenchimentoCadastar = DetalhesPreenchimento()
                DetalhesPreenchimentoCadastar.DataCadastro = date.today()
                DetalhesPreenchimentoCadastar.LVEVerificacao = LVEVerif
                DetalhesPreenchimentoCadastar.Status = StatusVerificacao.objects.filter(NomeStatus="Não Iniciada")[0]
                DetalhesPreenchimentoCadastar.Verificacao = Verifica
                DetalhesPreenchimentoCadastar.Atividade = Atividade.objects.filter(id=IDAtividade)[0]
                DetalhesPreenchimentoCadastar.save()

                ItensLVE = ItemLVEVerificacao.objects.filter(LVEVerificacao=LVEVerificacao.objects.filter(id=IDLve)[0])
                for ItemLVE in ItensLVE:
                    PreenchimentoLVENv = PreenchimentoLVE()
                    PreenchimentoLVENv.Grupo = ItemLVE.Grupo
                    PreenchimentoLVENv.Nome = ItemLVE.Nome
                    PreenchimentoLVENv.PesoItem = ItemLVE.PesoItem
                    PreenchimentoLVENv.Selecao = ItemLVE.Selecao
                    PreenchimentoLVENv.LVEVerificacao = LVEVerif
                    PreenchimentoLVENv.Verificacao = Verifica
                    PreenchimentoLVENv.DetalhesPreenchimento = DetalhesPreenchimentoCadastar
                    PreenchimentoLVENv.save()

                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")
            elif (requests.POST.get('Copiar')):
                IDLveCopiar = requests.POST.get('IDLveAtual')

                DetPreeCopiar = DetalhesPreenchimento.objects.get(id=IDLveCopiar)

                DetalhesPreenchimentoCadastar = DetalhesPreenchimento()
                DetalhesPreenchimentoCadastar.DataCadastro = date.today()
                DetalhesPreenchimentoCadastar.LVEVerificacao = DetPreeCopiar.LVEVerificacao
                DetalhesPreenchimentoCadastar.Status = StatusVerificacao.objects.filter(NomeStatus="Não Iniciada")[0]
                DetalhesPreenchimentoCadastar.Verificacao = DetPreeCopiar.Verificacao
                DetalhesPreenchimentoCadastar.Atividade = DetPreeCopiar.Atividade
                DetalhesPreenchimentoCadastar.save()

                ItensLVE = ItemLVEVerificacao.objects.filter(LVEVerificacao=DetPreeCopiar.LVEVerificacao)
                for ItemLVE in ItensLVE:
                    PreenchimentoLVENv = PreenchimentoLVE()
                    PreenchimentoLVENv.Grupo = ItemLVE.Grupo
                    PreenchimentoLVENv.Nome = ItemLVE.Nome
                    PreenchimentoLVENv.PesoItem = ItemLVE.PesoItem
                    PreenchimentoLVENv.Selecao = ItemLVE.Selecao
                    PreenchimentoLVENv.LVEVerificacao = DetPreeCopiar.LVEVerificacao
                    PreenchimentoLVENv.Verificacao = DetPreeCopiar.Verificacao
                    PreenchimentoLVENv.DetalhesPreenchimento = DetalhesPreenchimentoCadastar
                    ItemLveAntiga = PreenchimentoLVE.objects.filter(DetalhesPreenchimento=DetPreeCopiar,
                                                                    Grupo=ItemLVE.Grupo, Nome=ItemLVE.Nome,
                                                                    Selecao=ItemLVE.Selecao).first()
                    if (ItemLveAntiga.ValorVerificacaoCorrecao == "Х"):
                        PreenchimentoLVENv.ValorVerificacao = "Х"
                    PreenchimentoLVENv.save()

                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")
            elif (requests.POST.get('SalvarUnitario')):
                IDPreenchimentoLVE = requests.POST.get('IDPreenchimentoLVE')
                Funcao = requests.POST.get('Funcao')
                Valor = requests.POST.get('Valor')
                PreenchimentoLVEReq = PreenchimentoLVE.objects.filter(id=IDPreenchimentoLVE).first()
                if (Funcao == "AutoVerificacao"):
                    PreenchimentoLVEReq.ValorAutoVerificacao = Valor
                    PreenchimentoLVEReq.save()
                elif (Funcao == "Verificacao"):
                    PreenchimentoLVEReq.ValorVerificacao = Valor
                    PreenchimentoLVEReq.save()
                elif (Funcao == "Correcao"):
                    PreenchimentoLVEReq.ValorCorrecao = Valor
                    PreenchimentoLVEReq.save()
                elif (Funcao == "VerificacaoCorrecao"):
                    PreenchimentoLVEReq.ValorVerificacaoCorrecao = Valor
                    PreenchimentoLVEReq.save()

                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")
            elif (requests.POST.get('RemoverPreenchimento')):
                IDDetalhesPreenchimento = requests.POST.get('IDPreenchimento')
                DetalhesPreenchimentoReq = DetalhesPreenchimento.objects.filter(id=IDDetalhesPreenchimento).first()
                if (DetalhesPreenchimentoReq):
                    PreenchimentoLVE.objects.filter(DetalhesPreenchimento=DetalhesPreenchimentoReq).delete()
                    if (DetalhesPreenchimentoReq.PDFVerificacao):
                        DetalhesPreenchimentoReq.PDFVerificacao.delete()
                    if (DetalhesPreenchimentoReq.PDFCorrecao):
                        DetalhesPreenchimentoReq.PDFCorrecao.delete()
                    if (DetalhesPreenchimentoReq.PDFVerificacaoDaCorrecao):
                        DetalhesPreenchimentoReq.PDFVerificacaoDaCorrecao.delete()
                    DetalhesPreenchimentoReq.delete()

                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")
            else:
                Itens = json.loads(requests.POST.get('Itens'))
                IDAtualizar = requests.POST.get('IDAtualizar')
                ItemLVEVerificacao.objects.filter(LVEVerificacao=IDAtualizar).delete()
                LVEVerificacaoSelecionada = LVEVerificacao.objects.filter(id=IDAtualizar)[0]
                for LVE in Itens:
                    ItemAdd = ItemLVEVerificacao(Nome=LVE["Nome"], Grupo=LVE["Grupo"],
                                                 LVEVerificacao=LVEVerificacaoSelecionada, PesoItem=LVE["Peso"],
                                                 Selecao=LVE["Selecao"])
                    ItemAdd.save()

                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")


class IntegracaoView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, request, ID=None):
        context = request.session['user_info']
        AtividadeSelecionada = Atividade.objects.filter(id=ID).first()
        context["IDAtividade"] = AtividadeSelecionada
        IntegrForm = IntegracaoForm()
        IntegrForm.getData(ID)
        context["IntegracaoForm"] = IntegrForm
        return render(request, 'civil/Atividades/Integracao.html', context)

    @verify_user(tool='A1CIVAtividades')
    def post(self, requests, ID=None):
        context = requests.session['user_info']
        if requests.is_ajax():
            if (requests.POST.get('Cadastrar')):
                AtividadeReq = Atividade.objects.filter(id=ID).first()
                IntegracaoNv = Integracao(Atividade=AtividadeReq, DataCadastro=date.today(), OS=AtividadeReq.OS)
                IntegracaoNv.save()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")

            if (requests.POST.get('Apagar')):
                AtividadeReq = Atividade.objects.filter(id=ID).first()
                IDIntegracao = requests.POST.get('IDIntegracao')
                ItensDeletar = ItemIntegracao.objects.filter(Integracao=IDIntegracao)
                for item in ItensDeletar:
                    if (item.AnexoComentario):
                        item.AnexoComentario.delete()
                    item.delete()
                ArquivosIntegracao.objects.filter(Integracao=IDIntegracao).delete()
                Integracao.objects.filter(id=IDIntegracao).delete()

                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")

            if (requests.POST.get('SalvarObservacao')):
                AtividadeReq = Atividade.objects.filter(id=ID).first()
                Observacao = requests.POST.get('Observacao')
                IDIntegracao = requests.POST.get('IDIntegracao')
                IntegracaoNv = Integracao.objects.filter(id=IDIntegracao).first()
                IntegracaoNv.Observacao = Observacao
                IntegracaoNv.save()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")
            if (requests.POST.get('CadastrarResponsaveis')):
                Itens = json.loads(requests.POST.get('Itens'))
                IDAtualizar = requests.POST.get('IDAtualizar')
                AtividadeReq = Atividade.objects.filter(id=ID).first()
                IntegrReq = Integracao.objects.filter(id=IDAtualizar).first()
                ItensIntegracaoReq = ItemIntegracao.objects.filter(Integracao=IntegrReq)
                IdItens = []
                for Item in ItensIntegracaoReq:
                    Achou = False
                    for ItemAdd in Itens:
                        DisciplinaIntAdd = DisciplinaIntegracao.objects.filter(Disciplina=ItemAdd["Area"]).first()
                        if (Item.Responsavel == ItemAdd[
                            "Responsavel"] and Item.DisciplinaIntegracao == DisciplinaIntegracao):
                            Achou = True
                    if (Achou is False):
                        ItemIntegracao.objects.filter(id=Item.id).delete()
                for ItemAdd in Itens:
                    Achou = False
                    for Item in ItensIntegracaoReq:
                        if (Item.Responsavel == ItemAdd["Responsavel"] and Item.DisciplinaIntegracao == ItemAdd[
                            "Area"]):
                            Achou = True
                            IdItens.append(
                                {"ID": Item.id, "Responsavel": Item.Responsavel, "Area": Item.DisciplinaIntegracao})
                    if (Achou is False):
                        DisciplinaIntAdd = DisciplinaIntegracao.objects.filter(id=ItemAdd["Area"]).first()
                        StatusIntegr = StatusIntegracao.objects.filter(Status="Aguardando Resposta").first()
                        IntAdd = ItemIntegracao(Responsavel=ItemAdd["Responsavel"],
                                                DisciplinaIntegracao=DisciplinaIntAdd, Integracao=IntegrReq,
                                                Atividade=AtividadeReq, StatusIntegracao=StatusIntegr)
                        IntAdd.save()
                        IdItens.append({"ID": IntAdd.id, "Responsavel": IntAdd.Responsavel,
                                        "Area": IntAdd.DisciplinaIntegracao.id})

                response_data = {}
                response_data['result'] = 'Create post successful!'
                response_data['IDS'] = IdItens
                return HttpResponse(json.dumps(response_data), content_type="application/json")


class ItemIntegracaoView(View):
    def get(self, request, IDItemIntegracao=None):
        context = request.session['user_info']
        ItemIntegrReq = ItemIntegracao.objects.filter(id=IDItemIntegracao).first()
        ItensInteg = ItemIntegracao.objects.filter(Integracao=ItemIntegrReq.Integracao).exclude(id=IDItemIntegracao)
        if (context["username"] == ItemIntegrReq.Responsavel):
            context["UsuarioIntegracaoCorreto"] = True
        AtividadeSelecionada = ItemIntegrReq.Atividade
        context["IDAtividade"] = AtividadeSelecionada
        context["IDItemIntegracao"] = IDItemIntegracao
        context["IDIntegracao"] = ItemIntegrReq.Integracao.id
        context["ArquivoInt"] = ItemIntegrReq.AnexoComentario
        if (ItensInteg.count() > 0):
            context["OutrasDisciplinas"] = ItensInteg
        IntegrForm = ItemIntegracaoForm()
        IntegrForm.getData(AtividadeSelecionada.id, IDItemIntegracao)
        context["IntegracaoForm"] = IntegrForm
        if (context["username"] == ItemIntegrReq.Responsavel or context[
            "username"] == ItemIntegrReq.Integracao.Responsavel):
            context["Permissao"] = "OK"
        return render(request, 'civil/Atividades/ItemIntegracao.html', context)

    def post(self, request, IDItemIntegracao=None):
        if request.is_ajax():
            Observacao = request.POST.get('Observacao')
            Status = request.POST.get('Status')
            StatusReq = StatusIntegracao.objects.filter(id=Status).first()
            ItemIntegrReq = ItemIntegracao.objects.filter(id=IDItemIntegracao).first()
            if ('Arquivo' in request.FILES):
                file_in_memory = request.FILES['Arquivo']
                if (ItemIntegrReq.AnexoComentario):
                    ItemIntegrReq.AnexoComentario.delete()
                ItemIntegrReq.AnexoComentario = file_in_memory
            ItemIntegrReq.StatusIntegracao = StatusReq
            ItemIntegrReq.ObservacaoIntegrador = Observacao
            if (StatusReq.Progresso == 1):
                ItemIntegrReq.DataPreenchimento = date.today()
            else:
                ItemIntegrReq.DataPreenchimento = None
            ItemIntegrReq.save()
            response_data = {}
            response_data['result'] = 'Create post successful!'
            response_data["Arquivo"] = ItemIntegrReq.AnexoComentario.name
            return HttpResponse(json.dumps(response_data), content_type="application/json")


class MinhasAtividadesView(View):
    def get(self, request):
        context = request.session['user_info']
        return render(request, 'civil/Atividades/MinhasAtividades.html', context)


class UploadArquivoView(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        if request.is_ajax():
            context = {}
            context["UserA1"] = request.session['user_info']["username"]
            if request.method == 'POST' and 'Arquivo' in request.FILES:
                if (request.FILES):
                    Descricao = request.POST.get('Descricao')
                    Etapa = request.POST.get('Etapa')
                    IDAtividade = request.POST.get('IDAtividade')
                    AtividadeReq = Atividade.objects.filter(id=IDAtividade).first()
                    file_in_memory = request.FILES['Arquivo']
                    ArquivoSalvar = Arquivos(EtapaArquivo=Etapa, DescricaoArquivo=Descricao,
                                             Responsavel=context["UserA1"], Atividade=AtividadeReq,
                                             DataUpload=date.today())
                    ArquivoSalvar.save()
                    ArquivoSalvar.Arquivo = file_in_memory
                    ArquivoSalvar.save()

                    response_data = {}
                    response_data['result'] = 'Create post successful!'
                    return HttpResponse(json.dumps(response_data), content_type="application/json")
            elif request.method == 'POST' and request.POST.get('Excluir'):
                IDArquivo = request.POST.get('IDArquivo')
                ArquivoExcl = Arquivos.objects.filter(id=IDArquivo).first()
                if (ArquivoExcl.Arquivo):
                    ArquivoExcl.Arquivo.delete()
                ArquivoExcl.delete()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")


class UploadArquivoIntegracaoView(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        if request.is_ajax():
            context = request.session['user_info']
            if 'Arquivo' in request.FILES:
                if (request.FILES):
                    Descricao = request.POST.get('Descricao')
                    IDIntegracao = request.POST.get('IDIntegracao')
                    IntegracaoReq = Integracao.objects.filter(id=IDIntegracao).first()
                    IDAtividade = request.POST.get('IDAtividade')
                    AtividadeReq = Atividade.objects.filter(id=IDAtividade).first()
                    file_in_memory = request.FILES['Arquivo']
                    ArquivoSalvar = ArquivosIntegracao(Integracao=IntegracaoReq, DescricaoArquivo=Descricao,
                                                       Responsavel=context["username"], Atividade=AtividadeReq,
                                                       DataUpload=date.today())
                    ArquivoSalvar.save()
                    ArquivoSalvar.Arquivo = file_in_memory
                    ArquivoSalvar.save()

                    response_data = {}
                    response_data['result'] = 'Create post successful!'
                    return HttpResponse(json.dumps(response_data), content_type="application/json")
            elif request.POST.get('Excluir'):
                IDArquivo = request.POST.get('IDArquivo')
                ArquivoExcl = ArquivosIntegracao.objects.filter(id=IDArquivo).first()
                if (ArquivoExcl.Arquivo):
                    ArquivoExcl.Arquivo.delete()
                ArquivoExcl.delete()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")


class RelatoriosProgressoView(View):
    @verify_user(tool='A1CIVRelatorioProgresso')
    def get(self, requests):
        context = {}
        RelatForm = RelatoriosForm()
        context["RelatoriosForm"] = RelatForm
        return render(requests, 'civil/Relatorios/Progresso.html', context)


class NotasAtividades(View):
    @verify_user(tool='A1CIVNotasAtividades')
    def get(self, requests):
        context = {}
        NotasAtivFrm = NotasAtividadesForm()
        context["NotasAtividadesForm"] = NotasAtivFrm
        return render(requests, 'civil/Relatorios/NotasAtividades.html', context)


class IndicadoresVerificacaoView(View):
    @verify_user(tool='A1CIVIndicadoresVerificacao')
    def get(self, requests):
        context = {}
        NotasAtivFrm = NotasAtividadesForm()
        context["NotasAtividadesForm"] = NotasAtivFrm
        form = AutoVerificacaoForm()
        context["form"] = form
        UsuariosRet = []
        for user in Usuario.objects.all():
            UsuariosRet.append({"User": user.UsuarioLoginA1, "Nome": user.Nome})
        context["UsuariosList"] = UsuariosRet
        return render(requests, 'civil/Relatorios/IndicadoresVerificacao.html', context)


class IndicadoresVerificacaoPessoalView(View):
    @verify_user(tool='A1CIVAtividades')
    def get(self, requests):
        context = requests.session['user_info']
        NotasAtivFrm = NotasAtividadesForm()
        context["NotasAtividadesForm"] = NotasAtivFrm
        form = AutoVerificacaoForm()
        context["form"] = form
        UsuariosRet = [{"User": context["username"], "Nome": context["name"]}]
        context["UsuariosList"] = UsuariosRet
        return render(requests, 'civil/Relatorios/IndicadoresVerificacao.html', context)


class DownloadReport(View):
    def get(self, request, NomeArquivo):
        Pasta = "//carvalho/eng/APL/CIVIL/A1CIV/ArquivosExportados/"
        Caminho = os.path.join(Pasta, NomeArquivo + ".xlsx")
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(Caminho)
                return response
        raise Http404


class DownloadArquivosAtividades(View):
    def get(self, request, base, id, etapa, arquivo):
        Pasta = "//carvalho/eng/APL/CIVIL/A1CIV/"
        Caminho = os.path.join(Pasta, base, id, etapa, arquivo)
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(Caminho)
                return response
        raise Http404


class DownloadArquivosIntegracao(View):
    def get(self, request, base, id, inte, etapa, arquivo):
        Pasta = "//carvalho/eng/APL/CIVIL/A1CIV/"
        Caminho = os.path.join(Pasta, base, id, inte, etapa, arquivo)
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(Caminho)
                return response
        raise Http404


class DownloadAnexoIntegracao(View):
    def get(self, request, base, id, inte, anex, etapa, idarq, arquivo):
        Pasta = "//carvalho/eng/APL/CIVIL/A1CIV/"
        Caminho = os.path.join(Pasta, base, id, inte, anex, etapa, idarq, arquivo)
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(Caminho)
                return response
        raise Http404


class DownloadTemplateCadastroAtividades(View):
    def get(self, request):
        Caminho = "//carvalho/eng/APL/CIVIL/A1CIV/ArquivosSistema/TemplateInserçãoVáriasAtividades.xlsx"
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(),
                                        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(Caminho)
                return response
        raise Http404


class UploadCadastroLote(View):
    @verify_user(tool='A1CIVCadastrarAtividade')
    def post(self, request):
        if request.is_ajax():
            context = request.session['user_info']
            if 'Arquivo' in request.FILES:
                if (request.FILES):
                    IDOS = request.POST.get('IDOS')
                    file_in_memory = request.FILES['Arquivo']
                    Resp = context["username"]
                    OSSel = OrdemServico.objects.get(id=IDOS)
                    Cadastro = CadastroAtividadeLote(OS=OSSel, Responsavel=Resp, Data=date.today())
                    Cadastro.save()
                    Cadastro.ArquivoExcel = file_in_memory
                    Cadastro.save()
                    response_data = {}
                    response_data['id'] = Cadastro.id
                    return HttpResponse(json.dumps(response_data), content_type="application/json")


from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse

class RelatoriosProgressoCadastroView(View):
    @verify_user(tool='A1CIVRelatorioProgresso')
    def get(self, requests, ID):
        context = {}
        CadastroLote = CadastroAtividadeLote.objects.get(id=ID)
        directory = folder + ArquivoCadastroLote(CadastroLote, file_name)
        context["Cadastro"] = CadastroLote
        #return HttpResponseRedirect(reverse('NotasAtividades'))
        return render(requests, 'civil/CadastrarAtividadeLote.html', context)


class InsertExcelLote(View):
    @verify_user(tool='A1CIVCadastrarAtividade')
    def post(self, requests, ID):
        print("OI")
        return render(requests, 'civil/CadastrarAtividadeLote.html')

    def get(self, requests, ID):
        context = requests.session['user_info']
        task = task_civil_lote.delay(context, ID)
        return render(requests, 'civil/ProgressTest.html', {'task_id': task.task_id, 'ID': ID})


class ExportarAtividades(View):
    @verify_user(tool='A1CIVAtividades')
    def post(self, request):
        if request.is_ajax():
            self.LimparArquivosVelhos()
            context = request.session['user_info']
            DadosAtividades = json.loads(request.POST.get('Atividades'))
            date = datetime.now().strftime("%d_%m_%Y-%I_%M_%S_%p")
            NomeArquivo = f"AtividadesExportadas_{date}"
            ArquivoNovo = f"//carvalho/eng/APL/CIVIL/A1CIV/ArquivosExportados/{NomeArquivo}.xlsx"
            ArquivoBase = "//carvalho/eng/APL/CIVIL/A1CIV/ArquivosSistema/TemplateInserçãoVáriasAtividades.xlsx"
            copyfile(ArquivoBase, ArquivoNovo)
            AtividadesExportar = []
            for ID in DadosAtividades:
                Ativ = Atividade.objects.get(id=ID)
                AtividadesExportar.append(Ativ)
            self.PreencherArquivo(AtividadesExportar, ArquivoNovo)
            response_data = {}
            response_data["NomeArquivo"] = NomeArquivo
            return HttpResponse(json.dumps(response_data), content_type="application/json")

    def PreencherArquivo(self, Atividades, ArquivoNovo):
        wb = openpyxl.load_workbook(ArquivoNovo, data_only=True)
        worksheet = wb[wb.sheetnames[0]]
        NumeroLinha = 11
        NumeroColuna = 1
        Contador = 1
        for Ativ in Atividades:
            EstudoAtiv = ConceitoEstudo.objects.filter(Atividade=Ativ).order_by("-DataCadastro").first()
            CalculoAtiv = Calculo.objects.filter(Atividade=Ativ).order_by("-DataCadastro").first()
            ModeloAtiv = Modelo.objects.filter(Atividade=Ativ).order_by("-DataCadastro").first()
            DocumentoAtiv = Documento.objects.filter(Atividade=Ativ).order_by("-DataCadastro").first()
            Verificacoes = Verificacao.objects.filter(Atividade=Ativ).order_by("-DataCadastro")
            VerificacaoAtiv = Verificacoes.first()
            StatusEmissaoAtiv = Ativ.StatusEmissao
            if (StatusEmissaoAtiv is None):
                StatusEmissaoAtiv = StatusEmissao.objects.filter(Progresso=0).first()
            for verif in Verificacoes:
                if (verif.Status.Progresso < VerificacaoAtiv.Status.Progresso):
                    VerificacaoAtiv = verif
            IntegracaoAtiv = Integracao.objects.filter(Atividade=Ativ).order_by("-DataCadastro").first()
            worksheet.cell(row=NumeroLinha, column=1).value = Contador
            worksheet.cell(row=NumeroLinha, column=2).value = Ativ.Disciplina.Nome
            worksheet.cell(row=NumeroLinha, column=3).value = Ativ.Status.Status
            worksheet.cell(row=NumeroLinha, column=4).value = Ativ.CodigoDocumento
            worksheet.cell(row=NumeroLinha, column=5).value = Ativ.Revisao
            worksheet.cell(row=NumeroLinha, column=6).value = Ativ.QtdDesenhos
            worksheet.cell(row=NumeroLinha, column=7).value = Ativ.Tag
            if (Ativ.ComentarioCliente == True):
                worksheet.cell(row=NumeroLinha, column=8).value = "Sim"
            else:
                worksheet.cell(row=NumeroLinha, column=8).value = "Não"
            worksheet.cell(row=NumeroLinha, column=9).value = Ativ.StatusPDMSEngVolumetrica
            worksheet.cell(row=NumeroLinha, column=10).value = Ativ.AreaCorrespondente
            worksheet.cell(row=NumeroLinha, column=11).value = Ativ.Descricao
            worksheet.cell(row=NumeroLinha, column=12).value = Ativ.TipoDocumento.TipoDocumento
            worksheet.cell(row=NumeroLinha, column=13).value = Ativ.Finalidade.Finalidade
            if (EstudoAtiv):
                if (EstudoAtiv.DataPlanejamentoInterno):
                    worksheet.cell(row=NumeroLinha, column=14).value = EstudoAtiv.DataPlanejamentoInterno.strftime(
                        "%d/%m/%Y")
                worksheet.cell(row=NumeroLinha, column=15).value = EstudoAtiv.Responsavel
                worksheet.cell(row=NumeroLinha, column=16).value = EstudoAtiv.Status.NomeStatus
            if (CalculoAtiv):
                if (CalculoAtiv.DataPlanejamentoInterno):
                    worksheet.cell(row=NumeroLinha, column=17).value = CalculoAtiv.DataPlanejamentoInterno.strftime(
                        "%d/%m/%Y")
                worksheet.cell(row=NumeroLinha, column=18).value = CalculoAtiv.Responsavel
                worksheet.cell(row=NumeroLinha, column=19).value = CalculoAtiv.Status.NomeStatus
            if (ModeloAtiv):
                if (ModeloAtiv.DataPlanejamentoInterno):
                    worksheet.cell(row=NumeroLinha, column=20).value = ModeloAtiv.DataPlanejamentoInterno.strftime(
                        "%d/%m/%Y")
                worksheet.cell(row=NumeroLinha, column=21).value = ModeloAtiv.Responsavel
                worksheet.cell(row=NumeroLinha, column=22).value = ModeloAtiv.Status.NomeStatus
            if (DocumentoAtiv):
                if (DocumentoAtiv.DataPlanejamentoInterno):
                    worksheet.cell(row=NumeroLinha, column=23).value = DocumentoAtiv.DataPlanejamentoInterno.strftime(
                        "%d/%m/%Y")
                worksheet.cell(row=NumeroLinha, column=24).value = DocumentoAtiv.Responsavel
                worksheet.cell(row=NumeroLinha, column=25).value = DocumentoAtiv.Status.NomeStatus
            if (VerificacaoAtiv):
                if (VerificacaoAtiv.DataPlanejamentoInterno):
                    worksheet.cell(row=NumeroLinha, column=26).value = VerificacaoAtiv.DataPlanejamentoInterno.strftime(
                        "%d/%m/%Y")
                worksheet.cell(row=NumeroLinha, column=27).value = VerificacaoAtiv.Responsavel
                worksheet.cell(row=NumeroLinha, column=28).value = VerificacaoAtiv.Status.NomeStatus
            if (IntegracaoAtiv):
                if (IntegracaoAtiv.DataPrazoIntegracao):
                    worksheet.cell(row=NumeroLinha, column=29).value = IntegracaoAtiv.DataPrazoIntegracao.strftime(
                        "%d/%m/%Y")
                worksheet.cell(row=NumeroLinha, column=30).value = IntegracaoAtiv.Responsavel
                worksheet.cell(row=NumeroLinha, column=31).value = IntegracaoAtiv.StatusAutomatico
            if (Ativ.DataPrazoEmissao):
                worksheet.cell(row=NumeroLinha, column=32).value = Ativ.DataPrazoEmissao.strftime("%d/%m/%Y")
            worksheet.cell(row=NumeroLinha, column=33).value = Ativ.ResponsavelEmissao
            worksheet.cell(row=NumeroLinha, column=34).value = StatusEmissaoAtiv.NomeStatus

            NumeroLinha += 1
        wb.save(ArquivoNovo)

    def LimparArquivosVelhos(self):
        now = time.time()
        folder = "//carvalho/eng/APL/CIVIL/A1CIV/ArquivosExportados/"
        for f in os.listdir(folder):
            if os.stat(os.path.join(folder, f)).st_mtime < now - 7 * 86400:
                if os.path.isfile(os.path.join(folder, f)):
                    os.remove(os.path.join(folder, f))


class CadastroAtividadeLoteUnico(View):
    @verify_user(tool='A1CIVCadastrarAtividade')
    def post(self, request):
        if request.is_ajax():
            context = request.session['user_info']
            DadosAtividade = json.loads(request.POST.get('Atividade'))
            IDCadastro = request.POST.get('IDCad')
            CadastroAtividade = CadastroAtividadeLote.objects.get(id=IDCadastro)
            Erro = CriarAtividadeLote(DadosAtividade, CadastroAtividade, context)
            response_data = {}
            response_data["Erros"] = Erro
            return HttpResponse(json.dumps(response_data), content_type="application/json")


def CriarAtividadeLote(DadosAtividade, Cadastro, context):
    FormatoData = '%Y-%m-%d %H:%M:%S'
    print("CHEGOU")
    UsuarioAtual = Usuario.objects.get(UsuarioLoginA1=context["username"])
    Erro = ""
    Ativ_DB = Atividade.objects.filter(OS=Cadastro.OS, CodigoDocumento=DadosAtividade["CodDoc"],
                                       Revisao=DadosAtividade["Rev"])
    if Ativ_DB:
        Erro += 'Dado duplicado, '

    Ativd = Atividade()
    Ativd.OS = Cadastro.OS
    DisciplinaCad = Disciplina.objects.filter(Nome=DadosAtividade["Disciplina"]).first()

    if (DisciplinaCad):
        Ativd.Disciplina = DisciplinaCad
    else:
        Erro += "Disciplina, "
    StatusAtiv = StatusAtividade.objects.filter(Status=DadosAtividade["Status"]).first()
    if (StatusAtiv):
        Ativd.Status = StatusAtiv
    else:
        Erro += "Status, "

    FinalidAtiv = FinalidadeAtividade.objects.filter(Finalidade=DadosAtividade["Finalidade"]).first()
    if (FinalidAtiv):
        Ativd.Finalidade = FinalidAtiv
    else:
        Erro += "Finalidade, "
    Ativd.Descricao = DadosAtividade["DescObs"]
    if (DadosAtividade["CodDoc"]):
        Ativd.CodigoDocumento = DadosAtividade["CodDoc"]
    else:
        Erro += "Sem Cód Doc, "
    if (DadosAtividade["Rev"]):
        Ativd.Revisao = DadosAtividade["Rev"]
    else:
        Erro += "Revisão não indicada, "
    Ativd.QtdDesenhos = DadosAtividade["QtdDes"]
    Ativd.Tag = DadosAtividade["TagRefe"]
    if (DadosAtividade["ComentCliente"] == "SIM"):
        Ativd.ComentarioCliente = True
    elif (DadosAtividade["ComentCliente"] == "NÃO"):
        Ativd.ComentarioCliente = False
    else:
        Erro += "Comentário Cliente, "
    Ativd.StatusPDMSEngVolumetrica = DadosAtividade["StatusPDMS"]
    Ativd.AreaCorrespondente = DadosAtividade["AreaProjeto"]

    TipoDoc = TipoDocumentoAtividade.objects.filter(TipoDocumento=DadosAtividade["TipoDoc"]).first()
    if (TipoDoc):
        Ativd.TipoDocumento = TipoDoc
    else:
        Erro += "Tipo Documento, "

    RespEmissao = Usuario.objects.filter(UsuarioLoginA1=DadosAtividade["ResponsavelEmissao"]).first()
    if (RespEmissao):
        Ativd.ResponsavelEmissao = RespEmissao.UsuarioLoginA1
    elif (UsuarioAtual):
        Ativd.ResponsavelEmissao = UsuarioAtual.UsuarioLoginA1
    else:
        Erro += "Resp Emissão, "

    if (Erro == ""):
        Ativd.save()
        if (DadosAtividade["DataEmissao"]):
            if is_valid_date((datetime.strptime(str(DadosAtividade["DataEmissao"]), FormatoData)).date()):
                Erro += "Data Emissão, "
            else:
                Ativd.DataPrazoEmissao = (datetime.strptime(str(DadosAtividade["DataEmissao"]), FormatoData)).date()
                Ativd.save()
        else:
            Erro += "Data Emissão, "

        if (DadosAtividade["DataIntegracao"]):
            if ((datetime.strptime(str(DadosAtividade["DataIntegracao"]), FormatoData)).date()):
                RespInt = Usuario.objects.get(UsuarioLoginA1=DadosAtividade["RespIntegracao"])
                Inte = Integracao()
                Inte.Atividade = Ativd
                if is_valid_date((datetime.strptime(str(DadosAtividade["DataIntegracao"]), FormatoData)).date()):
                    Erro += "Data Integração, "
                else:
                    Inte.DataPrazoIntegracao = (datetime.strptime(str(DadosAtividade["DataIntegracao"]), FormatoData)).date()
                Inte.OS = Cadastro.OS
                Inte.DataCadastro = date.today()
                if (RespInt):
                    Inte.Responsavel = RespInt.UsuarioLoginA1
                elif (UsuarioAtual):
                    Inte.Responsavel = UsuarioAtual.UsuarioLoginA1
                Inte.save()
            else:
                Erro += "Data Integração, "

        if (DadosAtividade["DataEstudo"]):
            EstudoNIniciado = StatusConceitoEstudo.objects.filter(Progresso=0)[0]
            ConceitoEst = ConceitoEstudo()
            ConceitoEst.Status = EstudoNIniciado
            ConceitoEst.Atividade = Ativd
            ConceitoEst.DataNaoIniciado = date.today()

            if is_valid_date((datetime.strptime(str(DadosAtividade["DataEstudo"]), FormatoData)).date()):
                Erro += "Data Estudo, "
            else:
                ConceitoEst.DataPlanejamentoInterno = (
                    datetime.strptime(str(DadosAtividade["DataEstudo"]), FormatoData)).date()
            ConceitoEst.OS = Cadastro.OS
            RespEstudo = Usuario.objects.get(UsuarioLoginA1=DadosAtividade["RespEstudo"])
            if (RespEstudo):
                ConceitoEst.Responsavel = RespEstudo.UsuarioLoginA1
            elif (UsuarioAtual):
                ConceitoEst.Responsavel = UsuarioAtual.UsuarioLoginA1
            if (UsuarioAtual):
                ConceitoEst.ResponsavelNaoIniciado = UsuarioAtual.UsuarioLoginA1
            ConceitoEst.save()

        if (DadosAtividade["DataCalculo"]):
            CalculoNIniciado = StatusCalculo.objects.filter(Progresso=0)[0]
            Calc = Calculo()
            Calc.Status = CalculoNIniciado
            Calc.Atividade = Ativd
            if is_valid_date((datetime.strptime(str(DadosAtividade["DataCalculo"]), FormatoData)).date()):
                Erro += "Data Cálculo, "
            else:
                Calc.DataPlanejamentoInterno = (datetime.strptime(str(DadosAtividade["DataCalculo"]), FormatoData)).date()
            Calc.OS = Cadastro.OS
            Calc.DataNaoIniciado = date.today()
            RespCalculo = Usuario.objects.filter(UsuarioLoginA1=DadosAtividade["RespCalculo"]).first()
            if (RespCalculo):
                Calc.Responsavel = RespCalculo.UsuarioLoginA1
            elif (UsuarioAtual):
                Calc.Responsavel = UsuarioAtual.UsuarioLoginA1
            if (UsuarioAtual):
                Calc.ResponsavelNaoIniciado = UsuarioAtual.UsuarioLoginA1
            Calc.save()

        if (DadosAtividade["DataModelo"]):
            ModNIniciado = StatusModelo.objects.filter(Progresso=0)[0]
            Mod = Modelo()
            Mod.Status = ModNIniciado
            Mod.Atividade = Ativd
            if is_valid_date((datetime.strptime(str(DadosAtividade["DataModelo"]), FormatoData)).date()):
                Erro += "Data Modelo, "
            else:
                Mod.DataPlanejamentoInterno = (datetime.strptime(str(DadosAtividade["DataModelo"]), FormatoData)).date()
            Mod.OS = Cadastro.OS
            Mod.DataNaoIniciado = date.today()
            Resp = Usuario.objects.get(UsuarioLoginA1=DadosAtividade["RespModelo"])
            if (Resp):
                Mod.Responsavel = Resp.UsuarioLoginA1
            elif (UsuarioAtual):
                Mod.Responsavel = UsuarioAtual.UsuarioLoginA1
            if (UsuarioAtual):
                Mod.ResponsavelNaoIniciado = UsuarioAtual.UsuarioLoginA1
            Mod.save()
            Verificacac = Verificacao()
            VerifNIniciado = StatusVerificacao.objects.filter(Progresso=0)[0]
            Verificacac.Status = VerifNIniciado
            Verificacac.Modelo = Mod
            Verificacac.DataNaoIniciado = date.today()
            RespVer = Usuario.objects.get(UsuarioLoginA1=DadosAtividade["RespVerificacao"])
            if (RespVer):
                Verificacac.Responsavel = RespVer.UsuarioLoginA1
            elif (UsuarioAtual):
                Verificacac.Responsavel = UsuarioAtual.UsuarioLoginA1
            if (UsuarioAtual):
                Verificacac.ResponsavelNaoIniciado = UsuarioAtual.UsuarioLoginA1
            if (DadosAtividade["DataVerificacao"]):
                if (is_valid_date((datetime.strptime(str(DadosAtividade["DataVerificacao"]), FormatoData)).date())):
                    Erro += "Data Verificação, "
                else:
                    Verificacac.DataPlanejamentoInterno = (
                        datetime.strptime(str(DadosAtividade["DataVerificacao"]), FormatoData)).date()
            else:
                if (is_valid_date((datetime.strptime(str(DadosAtividade["DataModelo"]), FormatoData)).date())):
                    Erro += "Data Modelo ou Verificação, "
                else:
                    Verificacac.DataPlanejamentoInterno = (
                        datetime.strptime(str(DadosAtividade["DataModelo"]), FormatoData)).date()
            Verificacac.OS = Cadastro.OS
            Verificacac.Atividade = Ativd
            Verificacac.save()

        if (DadosAtividade["DataDocumento"]):
            DocNIniciado = StatusDocumento.objects.filter(Progresso=0)[0]
            Doc = Documento()
            Doc.Status = DocNIniciado
            Doc.Atividade = Ativd
            if (is_valid_date((datetime.strptime(str(DadosAtividade["DataDocumento"]), FormatoData)).date())):
                Erro += "Data Documento, "
            else:
                Doc.DataPlanejamentoInterno = (datetime.strptime(str(DadosAtividade["DataDocumento"]), FormatoData)).date()
            Doc.OS = Cadastro.OS
            Doc.DataNaoIniciado = date.today()
            Resp = Usuario.objects.get(UsuarioLoginA1=DadosAtividade["RespDocumento"])
            if (Resp):
                Doc.Responsavel = Resp.UsuarioLoginA1
            if (UsuarioAtual):
                Doc.ResponsavelNaoIniciado = UsuarioAtual.UsuarioLoginA1
            Doc.save()
            Verificacac = Verificacao()
            VerifNIniciado = StatusVerificacao.objects.filter(Progresso=0)[0]
            Verificacac.Status = VerifNIniciado
            Verificacac.Documento = Doc
            Verificacac.DataNaoIniciado = date.today()
            RespVer = Usuario.objects.get(UsuarioLoginA1=DadosAtividade["RespVerificacao"])
            if (RespVer):
                Verificacac.Responsavel = RespVer.UsuarioLoginA1
            elif (UsuarioAtual):
                Verificacac.Responsavel = UsuarioAtual.UsuarioLoginA1
            if (UsuarioAtual):
                Verificacac.ResponsavelNaoIniciado = UsuarioAtual.UsuarioLoginA1
            if (DadosAtividade["DataVerificacao"]):
                if (is_valid_date((datetime.strptime(str(DadosAtividade["DataVerificacao"]), FormatoData)).date())):
                    Erro += "Data Verificação, "
                else:
                    Verificacac.DataPlanejamentoInterno = (
                        datetime.strptime(str(DadosAtividade["DataVerificacao"]), FormatoData)).date()
            else:
                if (is_valid_date((datetime.strptime(str(DadosAtividade["DataModelo"]), FormatoData)).date())):
                    Erro += "Data Modelo, "
                else:
                    Verificacac.DataPlanejamentoInterno = (
                        datetime.strptime(str(DadosAtividade["DataModelo"]), FormatoData)).date()
            Verificacac.OS = Cadastro.OS
            Verificacac.Atividade = Ativd
            Verificacac.save()

        if (DadosAtividade["DataEstudo"] is None and DadosAtividade["DataCalculo"] is None and DadosAtividade[
            "DataModelo"] is None and DadosAtividade["DataDocumento"] is None):
            Erro += "Nenhuma Etapa Cadastrada, "

    ctrl = True
    if not Ativ_DB:
        Ativd.save()
    else:
        ctrl = False

    if (Erro != "") and ctrl:
        RemoverAtividadeMTD(Ativd.id)

    if (Erro == ""):
        return "Sem Erros"
    else:
        return "Não cadastrado, erros em: " + Erro[:-2]

from a1hub.utils import ProgressTask
from celery_progress.backend import ProgressRecorder

class A1Civ(ProgressTask):

    def __call__(self, *args, **kwargs):
        self.progress = ProgressRecorder(self)
        self.start_task()
        return self.run(*args, **kwargs)


    def cad_lote(self, context, id_):
        CadastroLote = CadastroAtividadeLote.objects.get(id=id_)
        excel_file = CadastroLote.ArquivoExcel
        wb = openpyxl.load_workbook(excel_file, data_only=True)

        worksheet = wb[wb.sheetnames[0]]
        header = 11
        NumeroLinha = header
        NumeroColuna = 1
        Cell = worksheet.cell(row=NumeroLinha, column=NumeroColuna)

        while(Cell.value != None):
            NumeroLinha += 1
            Cell = worksheet.cell(row=NumeroLinha, column=NumeroColuna)
        num_linhas = NumeroLinha - header

        self.new_progress(num_linhas)
        NumeroLinha = 11
        Cell = worksheet.cell(row=NumeroLinha, column=NumeroColuna)
        while(Cell.value != None):

            DadosLinha = {}
            DadosLinha["Nlinha"] = worksheet.cell(row=NumeroLinha, column=1).value
            DadosLinha["Disciplina"] = worksheet.cell(row=NumeroLinha, column=2).value
            DadosLinha["Status"] = worksheet.cell(row=NumeroLinha, column=3).value
            DadosLinha["CodDoc"] = worksheet.cell(row=NumeroLinha, column=4).value
            DadosLinha["Rev"] = worksheet.cell(row=NumeroLinha, column=5).value
            DadosLinha["QtdDes"] = worksheet.cell(row=NumeroLinha, column=6).value
            DadosLinha["TagRefe"] = worksheet.cell(row=NumeroLinha, column=7).value
            DadosLinha["ComentCliente"] = worksheet.cell(row=NumeroLinha, column=8).value
            DadosLinha["StatusPDMS"] = worksheet.cell(row=NumeroLinha, column=9).value
            DadosLinha["AreaProjeto"] = worksheet.cell(row=NumeroLinha, column=10).value
            DadosLinha["DescObs"] = worksheet.cell(row=NumeroLinha, column=11).value
            DadosLinha["TipoDoc"] = worksheet.cell(row=NumeroLinha, column=12).value
            DadosLinha["Finalidade"] = worksheet.cell(row=NumeroLinha, column=13).value
            DadosLinha["DataEstudo"] = worksheet.cell(row=NumeroLinha, column=14).value
            DadosLinha["RespEstudo"] = worksheet.cell(row=NumeroLinha, column=15).value
            DadosLinha["DataCalculo"] = worksheet.cell(row=NumeroLinha, column=17).value
            DadosLinha["RespCalculo"] = worksheet.cell(row=NumeroLinha, column=18).value
            DadosLinha["DataModelo"] = worksheet.cell(row=NumeroLinha, column=20).value
            DadosLinha["RespModelo"] = worksheet.cell(row=NumeroLinha, column=21).value
            DadosLinha["DataDocumento"] = worksheet.cell(row=NumeroLinha, column=23).value
            DadosLinha["RespDocumento"] = worksheet.cell(row=NumeroLinha, column=24).value
            DadosLinha["DataVerificacao"] = worksheet.cell(row=NumeroLinha, column=26).value
            DadosLinha["RespVerificacao"] = worksheet.cell(row=NumeroLinha, column=27).value
            DadosLinha["DataIntegracao"] = worksheet.cell(row=NumeroLinha, column=29).value
            DadosLinha["RespIntegracao"] = worksheet.cell(row=NumeroLinha, column=30).value
            DadosLinha["DataEmissao"] = worksheet.cell(row=NumeroLinha, column=32).value
            DadosLinha["ResponsavelEmissao"] = worksheet.cell(row=NumeroLinha, column=33).value

            Cell = worksheet.cell(row=NumeroLinha, column=NumeroColuna)
            worksheet.cell(row=NumeroLinha, column=34).value = CriarAtividadeLote(DadosLinha, CadastroLote, context)
            NumeroLinha += 1
            self.update_progress(NumeroLinha - header)
        directory = folder + ArquivoCadastroLote(CadastroLote, file_name)
        wb.save(directory)


@shared_task(bind=True, base=A1Civ, name='import_lote_civ')
def task_civil_lote(self, context, id_, *args, **kwargs):
    return self.cad_lote(context, id_)
