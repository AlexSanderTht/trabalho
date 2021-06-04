from weba1.utils import verify_user, upload  # IMPORTANTE PARA UPLOADS
from django.http import HttpResponse, JsonResponse
from django import forms
from django.core.files.uploadedfile import TemporaryUploadedFile
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.shortcuts import render, redirect
from .models import *
from .validarUser import *
from django import forms
from .forms import *
from datetime import date
import json
from django.core.files.uploadedfile import TemporaryUploadedFile
from django.views import View
from django.core.files.storage import FileSystemStorage, default_storage
import os


# Create your views here.

def Logout(requests):
    if requests.session.get('username'):
        del requests.session['username']
    if requests.session.get('password'):
        del requests.session['password']
    return redirect('/login')

def homegeral(requests):
    user_info = verify_usert(requests)
    if user_info:
        context = PermissoesUser(user_info)
        return render(requests, 'base.html', context)
    return redirect('/')


def GerenciarAcessos(requests):
    user_info = verify_usert(requests)
    if user_info:
        context = PermissoesUser(user_info)
        return render(requests, 'civil/GerenciarAcessos.html', context)
    return redirect('/')


def GerenciarAcessosAdmin(requests):
    user_info = verify_usert(requests)
    if user_info:
        context = PermissoesUser(user_info)
        context["Admins"] = UsuarioAdministrador.objects.all();
        return render(requests, 'civil/GerenciarAcessosAdmin.html', context)
    return redirect('/')


def GerenciarAcessosCadastroAtividades(requests):
    user_info = verify_usert(requests)
    if user_info:
        context = PermissoesUser(user_info)
        context["UsuariosCadastroAtividades"] = UsuarioCadastroAtividades.objects.all();
        return render(requests, 'civil/GerenciarAcessoUserCadastroAtividades.html', context)
    return redirect('/')


def GerenciarAcessosRelatorios(requests):
    user_info = verify_usert(requests)
    if user_info:
        context = PermissoesUser(user_info)
        context["UsuariosAcessoRelatorios"] = UsuarioRelatorios.objects.all();
        return render(requests, 'civil/GerenciarAcessoUserRelatorios.html', context)
    return redirect('/')


def GerenciarAcessosUserAtividades(requests):
    user_info = verify_usert(requests)
    if user_info:
        context = PermissoesUser(user_info)
        context["Usuarios"] = Usuario.objects.all();
        return render(requests, 'civil/GerenciarUsuariosAtividades.html', context)
    return redirect('/')


def ListaAtividades(requests):
    user_info = verify_usert(requests)
    if user_info:
        context = PermissoesUser(user_info)
        context["OSs"] = OrdemServico.objects.all();
        return render(requests, 'civil/ListaDeAtividades.html', context)
    return redirect('/')


def ApagarUsuarioAdmin(request, IDUSR=None):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        IDUSR = IDUSR[1:]
        if ("Admin" in context and context["Admin"] == 1 and IDUSR):
            UsuarioAdministrador.objects.filter(id=IDUSR).delete()
        if ("Admin" in context):
            return redirect('GerenciarAcessosAdmin')

    return redirect('/logout')


def ApagarUsuarioAcessoRelatorios(request, IDUSR=None):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        IDUSR = IDUSR[1:]
        if ("Admin" in context and context["Admin"] == 1 and IDUSR):
            UsuarioRelatorios.objects.filter(id=IDUSR).delete()

        if ("Admin" in context):
            return redirect('GerenciarAcessosRelatorios')

    return redirect('/logout')


def ApagarUsuarioCadastroAtividades(request, IDUSR=None):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        IDUSR = IDUSR[1:]
        if ("Admin" in context and context["Admin"] == 1 and IDUSR):
            UsuarioCadastroAtividades.objects.filter(id=IDUSR).delete()
        if ("Admin" in context):
            return redirect('GerenciarAcessosCadastroAtividades')

    return redirect('/logout')


def ApagarUsuario(request, IDUSR=None):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        IDUSR = IDUSR[1:]
        if ("Admin" in context or "PermissaoConf" in context and IDUSR):
            Usuario.objects.filter(id=IDUSR).delete()
        if ("Admin" in context or "PermissaoConf" in context):
            return redirect('GerenciarAcessosUserAtividades')

    return redirect('/logout')


def AdicionarUsuario(request):
    user_info = verify_usert(request)
    form = AdicionarUsuarioForm(request.POST or None)
    if user_info:
        context = PermissoesUser(user_info)
        if ("Admin" in context or "PermissaoConf" in context):
            if (request.method == 'POST'):
                if (form.is_valid()):
                    UsuarioAdm = Usuario()
                    UsuarioAdm.Nome = form.cleaned_data['Nome']
                    UsuarioAdm.UsuarioLoginA1 = form.cleaned_data['Usuario']
                    UsuarioAdm.save()
                    return redirect('GerenciarAcessosUserAtividades')
                else:
                    context['form'] = form
                    return render(request, 'civil/AdicionarUsuarioAtividades.html', context)
            else:
                form = AdicionarUsuarioForm()
                context['form'] = form;
                return render(request, 'civil/AdicionarUsuarioAtividades.html', context)
    return redirect('/logout')


def AdicionarUsuarioAdmin(request):
    user_info = verify_usert(request)
    form = AdicionarUsuarioForm(request.POST or None)
    if user_info:
        context = PermissoesUser(user_info)
        if ("Admin" in context and context["Admin"] == 1):
            if (request.method == 'POST'):
                if (form.is_valid()):
                    UsuarioAdm = UsuarioAdministrador()
                    UsuarioAdm.Nome = form.cleaned_data['Nome']
                    UsuarioAdm.UsuarioLoginA1 = form.cleaned_data['Usuario']
                    UsuarioAdm.save()
                    return redirect('GerenciarAcessosAdmin')
                else:
                    context['form'] = form
                    return render(request, 'civil/AdicionarUsuarioAdmin.html', context)
            else:
                form = AdicionarUsuarioForm()
                context['form'] = form;
                return render(request, 'civil/AdicionarUsuarioAdmin.html', context)
    return redirect('/logout')


def AdicionarUsuarioRelatorios(request):
    user_info = verify_usert(request)
    form = AdicionarUsuarioForm(request.POST or None)
    if user_info:
        context = PermissoesUser(user_info)
        if ("Admin" in context and context["Admin"] == 1):
            if (request.method == 'POST'):
                if (form.is_valid()):
                    UsuarioAdm = UsuarioRelatorios()
                    UsuarioAdm.Nome = form.cleaned_data['Nome']
                    UsuarioAdm.UsuarioLoginA1 = form.cleaned_data['Usuario']
                    UsuarioAdm.save()
                    return redirect('GerenciarAcessosRelatorios')
                else:
                    context['form'] = form
                    return render(request, 'civil/AdicionarUsuarioAcessoRelatorios.html', context)
            else:
                form = AdicionarUsuarioForm()
                context['form'] = form;
                return render(request, 'civil/AdicionarUsuarioAcessoRelatorios.html', context)
    return redirect('/logout')


def AdicionarUsuarioCadastroAtividades(request):
    user_info = verify_usert(request)
    form = AdicionarUsuarioForm(request.POST or None)
    if user_info:
        context = PermissoesUser(user_info)
        if ("Admin" in context and context["Admin"] == 1):
            if (request.method == 'POST'):
                if (form.is_valid()):
                    Usuario = UsuarioCadastroAtividades()
                    Usuario.Nome = form.cleaned_data['Nome']
                    Usuario.UsuarioLoginA1 = form.cleaned_data['Usuario']
                    Usuario.save()
                    return redirect('GerenciarAcessosCadastroAtividades')
                else:
                    context['form'] = form
                    return render(request, 'civil/AdicionarUsuarioCadastroAtividades.html', context)
            else:
                form = AdicionarUsuarioForm()
                context['form'] = form
                return render(request, 'civil/AdicionarUsuarioCadastroAtividades.html', context)
    return redirect('/logout')


def GerenciarOrdensDeServico(requests):
    user_info = verify_usert(requests)
    if user_info:
        context = PermissoesUser(user_info)
        context["OSs"] = OrdemServico.objects.all()
        return render(requests, 'civil/GerenciarOrdensDeServico.html', context)
    return redirect('/')


def AdicionarOrdemDeServico(request):
    user_info = verify_usert(request)
    form = AdicionarOrdemDeServicoForm(request.POST or None)
    if user_info:
        context = PermissoesUser(user_info)
        if (("Admin" in context and context["Admin"] == 1) or (
                "PermissaoConf" in context and context["PermissaoConf"] == 1)):
            if (request.method == 'POST'):
                if form.is_valid():
                    Os = OrdemServico()
                    Os.OS = form.cleaned_data['OS']
                    Os.Nome = form.cleaned_data['Nome']
                    Os.DataFinalPlanejamento = form.cleaned_data['DataFinalPlanejamento']
                    Os.save()
                    return redirect('GerenciarOrdensDeServico')
                else:
                    context['form'] = form
                    context['TituloPg'] = "Adicionar Ordem de Serviço";
                    return render(request, 'civil/AdicionarOrdemDeServico.html', context)
            else:
                form = AdicionarOrdemDeServicoForm()
                context['form'] = form
                context['TituloPg'] = "Adicionar Ordem de Serviço";
                return render(request, 'civil/AdicionarOrdemDeServico.html', context)
    return redirect('/logout')


def ApagarOrdemDeServico(request, IDUSR=None):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        IDUSR = IDUSR[1:]
        OSSelecionada = OrdemServico.objects.filter(id=IDUSR)[0]
        if ("Admin" in context or "PermissaoConf" in context):
            if (Atividade.objects.filter(OS=OSSelecionada).count() > 0):
                context[
                    "AvisoErro"] = "Não é possível remover {OsName} pois existem atividades cadastradas nela".format(
                    OsName=OSSelecionada.OS)
            else:
                OrdemServico.objects.filter(id=IDUSR).delete()

        if ("Admin" in context or "PermissaoConf" in context):
            return redirect('GerenciarOrdensDeServico')
    return redirect('/logout')


def EditarOrdemDeServico(request, IDUSR=None):
    user_info = verify_usert(request)
    IDUSR = IDUSR[1:]
    form = AdicionarOrdemDeServicoForm(request.POST or None)
    if user_info:
        context = PermissoesUser(user_info)
        if (("Admin" in context) or ("PermissaoConf" in context)):
            if (request.method == 'POST'):
                if form.is_valid():
                    Os = OrdemServico.objects.filter(id=IDUSR)[0]
                    Os.OS = form.cleaned_data['OS']
                    Os.Nome = form.cleaned_data['Nome']
                    Os.DataFinalPlanejamento = form.cleaned_data['DataFinalPlanejamento']
                    Os.save()
                    return redirect('GerenciarOrdensDeServico')
                else:
                    print(form)
                    context['form'] = form
                    context['TituloPg'] = "Editar Ordem de Serviço";
                    return render(request, 'civil/AdicionarOrdemDeServico.html', context)
            else:
                OSSelecionada = OrdemServico.objects.filter(id=IDUSR)[0]
                form = AdicionarOrdemDeServicoForm(request.POST or None, instance=OSSelecionada)
                context['form'] = form
                context['TituloPg'] = "Editar Ordem de Serviço";
                return render(request, 'civil/AdicionarOrdemDeServico.html', context)
    return redirect('/logout')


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
            context = {}
            context['form'] = form
            return render(request, 'civil/CadastrarAtividade.html', context)

    @verify_user(tool='A1CIVCadastrarAtividade')
    def get(self, request):
        user_info = request.session.get('user_info')
        print(user_info)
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
                            Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelVerificacao'])[0].UsuarioLoginA1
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
                            Usuario.objects.filter(Nome=form.cleaned_data['ResponsavelVerificacao'])[0].UsuarioLoginA1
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


def DetalhesAtividade(request, ID=None):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        AtividadeSelecionada = Atividade.objects.filter(id=ID)[0]
        context["IDAtividade"] = AtividadeSelecionada;
        FormProjReferencia = ProjetoReferenciaForm()
        context["FormProjReferencia"] = FormProjReferencia;
        FormComentarios = ComentariosForm()
        context["FormComentarios"] = FormComentarios;
        HoldForm = HoldsForm()
        context["HoldForm"] = HoldForm
        Verif = Verificacao.objects.filter(Atividade=ID, Modelo__isnull=False).order_by('-DataCadastro').first()
        if Verif:
            context["IDVerificacaoModelo"] = Verif.id;
        form = CadastroAtividadeForm(request.POST or None, instance=AtividadeSelecionada)
        context["form"] = form
        return render(request, 'civil/Atividades/DetalhesAtividade.html', context)
    return redirect('/logout')


def CriarProjetoReferencia(request):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        if request.method == 'POST':
            Titulo = request.POST.get('Titulo')
            Descricao = request.POST.get('Descricao')
            AtividadeID = request.POST.get('AtividadeID')
            Nome = context["UserName"]
            response_data = {}
            AtividadeSelecionada = Atividade.objects.filter(id=AtividadeID)[0]
            post = ProjetoReferencia(Atividade=AtividadeSelecionada, Nome=Nome, Titulo=Titulo, Descricao=Descricao);
            post.save()
            response_data['result'] = 'Create post successful!'
            response_data['postpk'] = post.pk
            response_data['text'] = post.Titulo

            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )
        else:
            return HttpResponse(
                json.dumps({"nothing to see": "this isn't happening"}),
                content_type="application/json"
            )
    return redirect('/logout')


def CriarComentario(request):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        if request.method == 'POST':
            Comentario = request.POST.get('Comentario')
            AtividadeID = request.POST.get('AtividadeID')
            Nome = context["UserName"]
            Origem = request.POST.get('Origem')
            response_data = {}
            AtividadeSelecionada = Atividade.objects.filter(id=AtividadeID)[0]
            post = ComentarioAtividade(Atividade=AtividadeSelecionada, ResponsavelComentario=Nome,
                                       Comentario=Comentario);
            if (Origem):
                post.TipoComentario = Origem;
            post.save()
            response_data['result'] = 'Create post successful!'
            response_data['postpk'] = post.pk
            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )
        else:
            return HttpResponse(
                json.dumps({"nothing to see": "this isn't happening"}),
                content_type="application/json"
            )
    return redirect('/logout')


def ApagarProjetoReferencia(request):
    user_info = verify_usert(request)
    if user_info:
        if request.method == 'POST':
            IDProjReferencia = request.POST.get('ID')
            response_data = {}
            ProjetoReferencia.objects.filter(id=IDProjReferencia).delete()
            response_data['result'] = 'Create post successful!'
            response_data['text'] = IDProjReferencia
            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )
        else:
            return HttpResponse(
                json.dumps({"nothing to see": "this isn't happening"}),
                content_type="application/json"
            )
    return redirect('/logout')


def ApagarComentario(request):
    user_info = verify_usert(request)
    if user_info:
        if request.method == 'POST':
            IDProjReferencia = request.POST.get('ID')
            response_data = {}
            ComentarioAtividade.objects.filter(id=IDProjReferencia).delete()
            response_data['result'] = 'Create post successful!'
            response_data['text'] = IDProjReferencia
            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )
        else:
            return HttpResponse(
                json.dumps({"nothing to see": "this isn't happening"}),
                content_type="application/json"
            )
    return redirect('/logout')


def CriarHold(request):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        if request.method == 'POST':
            Comentarios = request.POST.get('Comentarios')
            AtividadeID = request.POST.get('AtividadeID')
            TituloHold = request.POST.get('TituloHold')
            Nome = context["UserName"]
            response_data = {}

            AtividadeSelecionada = Atividade.objects.filter(id=AtividadeID)[0]
            print(AtividadeSelecionada)
            post = Hold(Atividade=AtividadeSelecionada, ResponsavelHold=Nome, Comentarios=Comentarios,
                        TituloHold=TituloHold);
            post.save()
            response_data['result'] = 'Create post successful!'
            response_data['postpk'] = post.pk

            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )
        else:
            return HttpResponse(
                json.dumps({"nothing to see": "this isn't happening"}),
                content_type="application/json"
            )
    return redirect('/logout')


def EditarHold(request):
    user_info = verify_usert(request)
    if user_info:
        context = PermissoesUser(user_info)
        if request.method == 'POST':
            Comentarios = request.POST.get('Comentarios')
            IdHold = request.POST.get('IdHold')
            ComentariosEmitidoComHold = request.POST.get('ComentariosEmitidoComHold')
            ComentariosHoldResolvido = request.POST.get('ComentariosHoldResolvido')
            TituloHold = request.POST.get('TituloHold')
            Nome = context["UserName"]
            response_data = {}
            # print(IdHold)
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
        else:
            return HttpResponse(
                json.dumps({"nothing to see": "this isn't happening"}),
                content_type="application/json"
            )
    return redirect('/logout')


def ApagarHold(request):
    user_info = verify_usert(request)
    if user_info:
        if request.method == 'POST':
            IDHold = request.POST.get('ID')
            response_data = {}
            Hold.objects.filter(id=IDHold).delete()
            response_data['result'] = 'Create post successful!'
            response_data['text'] = IDHold
            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )
        else:
            return HttpResponse(
                json.dumps({"nothing to see": "this isn't happening"}),
                content_type="application/json"
            )
    return redirect('/logout')


class Estudo(View):
    def get(self, request, IDEst=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            ConceitoEstudoRet = ConceitoEstudo.objects.filter(id=IDEst)[0]
            ConcEstudoForm = ConceitoEstudoForm(instance=ConceitoEstudoRet)
            ConcEstudoForm.getData(ConceitoEstudoRet.Atividade.id, IDEst, context["UserA1"])
            context["ConceitoEstudoForm"] = ConcEstudoForm;
            AtividadeSelecionada = ConceitoEstudoRet.Atividade;
            context["IDAtividade"] = AtividadeSelecionada;
            context["IDEstudo"] = IDEst;
            FormComentarios = ComentariosForm()
            context["FormComentarios"] = FormComentarios;
            return render(request, 'civil/Atividades/Estudo.html', context)
        return redirect('/logout')

    def post(self, request, IDEst=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            if (request.POST.get('IDEstudo') and request.POST.get('IDStatus') and request.POST.get(
                    'IDPessoa') and request.POST.get('DataOp')):
                IDEstudo = request.POST.get('IDEstudo')
                IDStatus = request.POST.get('IDStatus')
                NomePessoa = request.POST.get('IDPessoa')
                Data = request.POST.get('DataOp')
                ConceitoEstudoRet = ConceitoEstudo.objects.filter(id=IDEstudo)[0]
                stat = StatusConceitoEstudo.objects.filter(id=IDStatus)[0]
                ConceitoEstudoRet.Status = stat;
                # ConceitoEstudoRet.Responsavel = Usuario.objects.filter(Nome=NomePessoa)[0].UsuarioLoginA1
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
        return redirect('/logout')


class CalculoView(View):
    def get(self, request, IDCalculo=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            CalculoRetr = Calculo.objects.filter(id=IDCalculo)[0]
            CalculoFrm = CalculoForm(instance=CalculoRetr)
            CalculoFrm.getData(CalculoRetr.Atividade.id, IDCalculo, context["UserA1"])
            context["CalculoForm"] = CalculoFrm;
            AtividadeSelecionada = CalculoRetr.Atividade;
            context["IDAtividade"] = AtividadeSelecionada;
            context["IDCalculo"] = IDCalculo;
            FormComentarios = ComentariosForm()
            context["FormComentarios"] = FormComentarios;
            return render(request, 'civil/Atividades/Calculo.html', context)
        return redirect('/logout')

    def post(self, request, IDCalculo=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            if (request.POST.get('IDCalculo') and request.POST.get('IDStatus') and request.POST.get(
                    'IDPessoa') and request.POST.get('DataOp')):
                IDCalculo = request.POST.get('IDCalculo')
                IDStatus = request.POST.get('IDStatus')
                NomePessoa = request.POST.get('IDPessoa')
                Data = request.POST.get('DataOp')
                CalculoRet = Calculo.objects.filter(id=IDCalculo)[0]
                stat = StatusCalculo.objects.filter(id=IDStatus)[0]
                CalculoRet.Status = stat;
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
            form = CalculoForm(request.POST or None)
            print(form.is_valid())
            if (form.is_valid()):
                if (isinstance(form.cleaned_data['ArquivoPDF'], TemporaryUploadedFile) == False):
                    if (request.FILES):
                        file_in_memory = request.FILES['ArquivoPDF']
                        CalculoRet = Calculo.objects.filter(id=IDCalculo)[0]
                        if (CalculoRet.PDFCalculo):
                            CalculoRet.PDFCalculo.delete()
                        CalculoRet.PDFCalculo = file_in_memory
                        CalculoRet.NomeArquivo = file_in_memory.name
                        CalculoRet.save();

            return redirect('Calculo', IDCalculo=IDCalculo)
        return redirect('/logout')


class ModeloView(View):
    def get(self, request, IDModelo=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            ModeloRetr = Modelo.objects.filter(id=IDModelo)[0]
            ModeloFrm = ModeloForm(instance=ModeloRetr)
            ModeloFrm.getData(ModeloRetr.Atividade.id, IDModelo, context["UserA1"])
            context["ModeloForm"] = ModeloFrm;
            AtividadeSelecionada = ModeloRetr.Atividade;
            context["IDAtividade"] = AtividadeSelecionada;
            context["IDModelo"] = IDModelo;
            FormComentarios = ComentariosForm()
            context["FormComentarios"] = FormComentarios;
            return render(request, 'civil/Atividades/Modelo.html', context)
        return redirect('/logout')

    def post(self, request, IDModelo=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            if (request.POST.get('IDModelo') and request.POST.get('IDStatus') and request.POST.get(
                    'IDPessoa') and request.POST.get('DataOp')):
                IDModelo = request.POST.get('IDModelo')
                IDStatus = request.POST.get('IDStatus')
                NomePessoa = request.POST.get('IDPessoa')
                Data = request.POST.get('DataOp')
                ModeloRetr = Modelo.objects.filter(id=IDModelo)[0]
                stat = StatusModelo.objects.filter(id=IDStatus)[0]
                ModeloRetr.Status = stat;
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
            form = ModeloForm(request.POST or None)
            print(form.is_valid())
            if (form.is_valid()):
                if (isinstance(form.cleaned_data['ArquivoPDF'], TemporaryUploadedFile) == False):
                    if (request.FILES):

                        file_in_memory = request.FILES['ArquivoPDF']
                        ModeloRetr = Modelo.objects.filter(id=IDModelo)[0]
                        if (ModeloRetr.PDFModelo):
                            ModeloRetr.PDFModelo.delete()
                        ModeloRetr.PDFModelo = file_in_memory
                        ModeloRetr.NomeArquivo = file_in_memory.name
                        ModeloRetr.save();

            return redirect('Modelo', IDModelo=IDModelo)
        return redirect('/logout')


class VerificacaoModeloView(View):
    def get(self, request, Funcao=None, IDVerificacao=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            DetPreenchimento = DetalhesPreenchimento.objects.filter(Verificacao=IDVerificacao).first()
            VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
            VerificacaoFrm = VerificacaoForm(instance=VerificacaoRetr)
            VerificacaoFrm.getData(VerificacaoRetr.Atividade.id, IDVerificacao, context["UserA1"])
            context["VerificacaoForm"] = VerificacaoFrm;
            AtividadeSelecionada = VerificacaoRetr.Atividade;
            context["IDAtividade"] = AtividadeSelecionada;
            context["IDVerificacao"] = IDVerificacao;
            context["IDModelo"] = VerificacaoRetr.Modelo.id;
            FormComentarios = ComentariosForm()
            context["FormComentarios"] = FormComentarios;
            if (Funcao == "Correcao"):
                return render(request, 'civil/Atividades/CorrecaoModelo.html', context)
            if (Funcao == "VerificacaoCorrecao"):
                return render(request, 'civil/Atividades/VerificacaoCorrecaoModelo.html', context)
            else:
                return render(request, 'civil/Atividades/VerificacaoModelo.html', context)
        return redirect('/logout')

    def post(self, request, Correcao=None, IDVerificacao=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            if (request.POST.get('IDVerificacao') and request.POST.get('IDStatus') and request.POST.get(
                    'IDPessoa') and request.POST.get('DataOp')):
                IDVerificacao = request.POST.get('IDVerificacao')
                IDPreenchimento = request.POST.get('IDPreenchimento')
                DetPreenchimento = DetalhesPreenchimento.objects.filter(id=IDPreenchimento).first()
                IDStatus = request.POST.get('IDStatus')
                NomePessoa = request.POST.get('IDPessoa')
                Data = request.POST.get('DataOp')
                VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
                stat = StatusVerificacao.objects.filter(id=IDStatus)[0]
                VerificacaoRetr.Status = stat;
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

                if (stat.NomeStatus == "Verificado"):
                    DetPreenchimento.DataVerificacao = Data;

                if (stat.NomeStatus == "Corrigido"):
                    DetPreenchimento.DataCorrecao = Data;

                if (stat.NomeStatus == "Correção Reprovada"):
                    DetPreenchimento.DataCorrecaoVerificacao = Data;
                DetPreenchimento.save();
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
                        VerificacaoRetr.save();
                        DetPreenchimento.save();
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
                        VerificacaoRetr.save();
                        DetPreenchimento.save();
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
                        VerificacaoRetr.save();
                        DetPreenchimento.save();
                        # return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)

            return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)
        return redirect('/logout')


class VerificacaoDocumentoView(View):
    def get(self, request, Funcao=None, IDVerificacao=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            DetPreenchimento = DetalhesPreenchimento.objects.filter(Verificacao=IDVerificacao).first()
            VerificacaoRetr = Verificacao.objects.filter(id=IDVerificacao)[0]
            VerificacaoFrm = VerificacaoForm(instance=VerificacaoRetr)
            VerificacaoFrm.getData(VerificacaoRetr.Atividade.id, IDVerificacao, context["UserA1"])
            context["VerificacaoForm"] = VerificacaoFrm;
            AtividadeSelecionada = VerificacaoRetr.Atividade;
            context["IDAtividade"] = AtividadeSelecionada;
            context["IDVerificacao"] = IDVerificacao;
            context["IDDocumento"] = VerificacaoRetr.Documento.id;
            FormComentarios = ComentariosForm()
            context["FormComentarios"] = FormComentarios;

            if (Funcao == "Correcao"):
                return render(request, 'civil/Atividades/CorrecaoDocumento.html', context)
            if (Funcao == "VerificacaoCorrecao"):
                return render(request, 'civil/Atividades/VerificacaoCorrecaoDocumento.html', context)
            else:
                return render(request, 'civil/Atividades/VerificacaoDocumento.html', context)
        return redirect('/logout')

    def post(self, request, Correcao=None, IDVerificacao=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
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
                VerificacaoRetr.Status = stat;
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
                # DetPreenchimento.DataVerificacao = Data;

                # if (stat.NomeStatus == "Corrigido"):
                # DetPreenchimento.DataCorrecao = Data;

                # if (stat.NomeStatus == "Correção Reprovada"):
                # DetPreenchimento.DataCorrecaoVerificacao = Data;
                # DetPreenchimento.save();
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
                        VerificacaoRetr.save();
                        DetPreenchimento.save();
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
                        VerificacaoRetr.save();
                        DetPreenchimento.save();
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
                        VerificacaoRetr.save();
                        DetPreenchimento.save();
                        # return redirect('VerificacaoModelo', IDVerificacao=IDVerificacao)

            return redirect('VerificacaoDocumento', IDVerificacao=IDVerificacao)
        return redirect('/logout')


class DocumentoView(View):
    def get(self, request, IDDocumento=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            DocumentoRetr = Documento.objects.filter(id=IDDocumento)[0]
            DocumentoFrm = DocumentoForm(instance=DocumentoRetr)
            DocumentoFrm.getData(DocumentoRetr.Atividade.id, IDDocumento, context["UserA1"])
            context["DocumentoForm"] = DocumentoFrm;
            AtividadeSelecionada = DocumentoRetr.Atividade;
            context["IDAtividade"] = AtividadeSelecionada;
            context["IDDocumento"] = IDDocumento;
            FormComentarios = ComentariosForm()
            context["FormComentarios"] = FormComentarios;
            return render(request, 'civil/Atividades/Documento.html', context)
        return redirect('/logout')

    def post(self, request, IDDocumento=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            if (request.POST.get('IDDocumento') and request.POST.get('IDStatus') and request.POST.get(
                    'IDPessoa') and request.POST.get('DataOp')):
                IDDocumento = request.POST.get('IDDocumento')
                IDStatus = request.POST.get('IDStatus')
                NomePessoa = request.POST.get('IDPessoa')
                Data = request.POST.get('DataOp')
                DocumentoRetr = Documento.objects.filter(id=IDDocumento)[0]
                stat = StatusDocumento.objects.filter(id=IDStatus)[0]
                DocumentoRetr.Status = stat;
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
            form = DocumentoForm(request.POST or None)
            print(form.is_valid())
            if (form.is_valid()):
                if (isinstance(form.cleaned_data['ArquivoPDF'], TemporaryUploadedFile) == False):
                    if (request.FILES):

                        file_in_memory = request.FILES['ArquivoPDF']
                        DocumentoRetr = Documento.objects.filter(id=IDDocumento)[0]
                        if (DocumentoRetr.PDFDocumento):
                            DocumentoRetr.PDFDocumento.delete()
                        DocumentoRetr.PDFDocumento = file_in_memory
                        DocumentoRetr.NomeArquivo = file_in_memory.name
                        DocumentoRetr.save();

            return redirect('Documento', IDDocumento=IDDocumento)
        return redirect('/logout')


def EditarAtividade(request, ID=None):
    user_info = verify_usert(request)
    form = CadastroAtividadeForm(request.POST or None)
    if user_info:
        context = PermissoesUser(user_info)
        if (("Admin" in context) or ("PermissaoConf" in context)):
            if (request.method == 'POST'):
                if form.is_valid():
                    print("valido")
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
                    print("não valido")
                    # form = CadastroAtividadeForm(request.POST or None)
                    context['form'] = form
                    return render(request, 'civil/Atividades/EditarAtividade.html', context)
            else:
                AtividadeSelecionada = Atividade.objects.filter(id=ID)[0]
                form = CadastroAtividadeForm(request.POST or None, instance=AtividadeSelecionada)
                form.getDatas(ID)
                context['form'] = form
                return render(request, 'civil/Atividades/EditarAtividade.html', context)
    return redirect('/logout')


class GerenciarLVEVerificacao(View):
    @verify_user(tool='A1CIVGerenciamento')
    def get(self, requests):
        #user_info = verify_usert(requests)
        #context = PermissoesUser(user_info)
        context = {}
        form = AutoVerificacaoForm()
        context["form"] = form
        return render(requests, 'civil/LVEsVerificacao.html', context)


    @verify_user(tool='A1CIVGerenciamento')
    def post(self, requests):
        print("a")
        print(requests.POST.get('Disciplina'))
        print(requests.POST.get('TipoVerifica'))
        print(requests.POST.get('Titulo'))
        print(requests.POST.get('NumeroDocumento'))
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
                print("b")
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
                print("c")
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
                print("d")
                return HttpResponse(
                    json.dumps(response_data),
                    content_type="application/json"
                )
        else:
            print("e")
            response_data = {}
            response_data['result'] = 'Create post successful!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")

class LVEs(View):
    def get(self, requests):
        user_info = verify_usert(requests)
        if user_info:
            context = PermissoesUser(user_info)
            return render(requests, 'civil/LVEs.html', context)
        return redirect('/')

    def post(self, requests):
        user_info = verify_usert(requests)
        if user_info and requests.is_ajax():
            Itens = json.loads(requests.POST.get('Itens'))
            IDAtualizar = requests.POST.get('IDAtualizar')
            ItemLVEVerificacao.objects.filter(LVEVerificacao=IDAtualizar).delete()
            LVEVerificacaoSelecionada = LVEVerificacao.objects.filter(id=IDAtualizar)[0]
            for LVE in Itens:
                print(LVE)
                ItemAdd = ItemLVEVerificacao(Nome=LVE["Nome"], Grupo=LVE["Grupo"],
                                             LVEVerificacao=LVEVerificacaoSelecionada, PesoItem=LVE["Peso"],
                                             Selecao=LVE["Selecao"])
                ItemAdd.save()

            response_data = {}
            response_data['result'] = 'Create post successful!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")


class PreenchimentoLVEView(View):
    def get(self, requests):
        user_info = verify_usert(requests)
        if user_info:
            context = PermissoesUser(user_info)
            return render(requests, 'civil/LVEs.html', context)
        return redirect('/')

    def post(self, requests):
        user_info = verify_usert(requests)
        if user_info and requests.is_ajax():
            if (requests.POST.get('Cadastrar')):
                IDLve = requests.POST.get('IDLve')
                IDPessoa = requests.POST.get('IDPessoa')
                IDAtividade = requests.POST.get('IDAtividade')
                IDCalculo = requests.POST.get('IDCalculo')
                IDModelo = requests.POST.get('IDModelo')
                IDDocumento = requests.POST.get('IDDocumento')
                LVEVerif = LVEVerificacao.objects.filter(id=IDLve).first()
                if (IDCalculo):
                    VerificacoesAtiv = Verificacao.objects.filter(Calculo=IDCalculo)
                elif (IDModelo):
                    VerificacoesAtiv = Verificacao.objects.filter(Modelo=IDModelo)
                elif (IDDocumento):
                    VerificacoesAtiv = Verificacao.objects.filter(Documento=IDDocumento)

                IDVerificacao = -1;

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
                        VerificacaoNova.save();
                        IDVerificacao = VerificacaoNova.id
                    elif (IDModelo):
                        VerificacaoNova = Verificacao(Responsavel=Usuario.objects.filter(id=IDPessoa)[0].UsuarioLoginA1,
                                                      Status=
                                                      StatusVerificacao.objects.filter(NomeStatus="Não Iniciada")[0],
                                                      DataCadastro=date.today(),
                                                      Modelo=Modelo.objects.filter(id=IDModelo)[0],
                                                      Atividade=Atividade.objects.filter(id=IDAtividade)[0])
                        VerificacaoNova.save();
                        IDVerificacao = VerificacaoNova.id
                    elif (IDDocumento):
                        VerificacaoNova = Verificacao(Responsavel=Usuario.objects.filter(id=IDPessoa)[0].UsuarioLoginA1,
                                                      Status=
                                                      StatusVerificacao.objects.filter(NomeStatus="Não Iniciada")[0],
                                                      DataCadastro=date.today(),
                                                      Documento=Documento.objects.filter(id=IDDocumento)[0],
                                                      Atividade=Atividade.objects.filter(id=IDAtividade)[0])
                        VerificacaoNova.save();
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
            elif (requests.POST.get('SalvarUnitario')):
                IDPreenchimentoLVE = requests.POST.get('IDPreenchimentoLVE')
                Funcao = requests.POST.get('Funcao')
                Valor = requests.POST.get('Valor')
                PreenchimentoLVEReq = PreenchimentoLVE.objects.filter(id=IDPreenchimentoLVE).first()
                if (Funcao == "AutoVerificacao"):
                    PreenchimentoLVEReq.ValorAutoVerificacao = Valor;
                    PreenchimentoLVEReq.save()
                elif (Funcao == "Verificacao"):
                    PreenchimentoLVEReq.ValorVerificacao = Valor;
                    PreenchimentoLVEReq.save()
                elif (Funcao == "Correcao"):
                    PreenchimentoLVEReq.ValorCorrecao = Valor;
                    PreenchimentoLVEReq.save()
                elif (Funcao == "VerificacaoCorrecao"):
                    PreenchimentoLVEReq.ValorVerificacaoCorrecao = Valor;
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
    def get(self, request, ID=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            AtividadeSelecionada = Atividade.objects.filter(id=ID).first()
            context["IDAtividade"] = AtividadeSelecionada;
            IntegrForm = IntegracaoForm()
            IntegrForm.getData(ID);
            context["IntegracaoForm"] = IntegrForm
            return render(request, 'civil/Atividades/Integracao.html', context)
        return redirect('/logout')

    def post(self, requests, ID=None):
        user_info = verify_usert(requests)
        if user_info and requests.is_ajax():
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
                            Achou = True;
                    if (Achou is False):
                        ItemIntegracao.objects.filter(id=Item.id).delete()
                for ItemAdd in Itens:
                    Achou = False
                    for Item in ItensIntegracaoReq:
                        if (Item.Responsavel == ItemAdd["Responsavel"] and Item.DisciplinaIntegracao == ItemAdd[
                            "Area"]):
                            Achou = True;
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
                response_data['IDS'] = IdItens;
                return HttpResponse(json.dumps(response_data), content_type="application/json")


class ItemIntegracaoView(View):
    def get(self, request, IDItemIntegracao=None):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            ItemIntegrReq = ItemIntegracao.objects.filter(id=IDItemIntegracao).first()
            ItensInteg = ItemIntegracao.objects.filter(Integracao=ItemIntegrReq.Integracao).exclude(id=IDItemIntegracao)
            if (context["UserA1"] == ItemIntegrReq.Responsavel):
                context["UsuarioIntegracaoCorreto"] = True;
            AtividadeSelecionada = ItemIntegrReq.Atividade;
            context["IDAtividade"] = AtividadeSelecionada;
            context["IDItemIntegracao"] = IDItemIntegracao;
            context["IDIntegracao"] = ItemIntegrReq.Integracao.id
            context["ArquivoInt"] = ItemIntegrReq.AnexoComentario
            if (ItensInteg.count() > 0):
                context["OutrasDisciplinas"] = ItensInteg;
            IntegrForm = ItemIntegracaoForm()
            IntegrForm.getData(AtividadeSelecionada.id, IDItemIntegracao);
            context["IntegracaoForm"] = IntegrForm
            return render(request, 'civil/Atividades/ItemIntegracao.html', context)
        return redirect('/logout')

    def post(self, request, IDItemIntegracao=None):
        user_info = verify_usert(request)
        if user_info and request.is_ajax():
            if request.method == 'POST':
                print("A")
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
                ItemIntegrReq.ObservacaoIntegrador = Observacao;
                ItemIntegrReq.DataPreenchimento = date.today();
                ItemIntegrReq.save()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                response_data["Arquivo"] = ItemIntegrReq.AnexoComentario.name;
                return HttpResponse(json.dumps(response_data), content_type="application/json")

            response_data = {}
            response_data['result'] = 'Create post successful!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")


class MinhasAtividadesView(View):
    def get(self, request):
        user_info = verify_usert(request)
        if user_info:
            context = PermissoesUser(user_info)
            return render(request, 'civil/Atividades/MinhasAtividades.html', context)
        return redirect('/logout')


class UploadArquivoView(View):
    def post(self, request):
        user_info = verify_usert(request)
        if user_info and request.is_ajax():
            context = PermissoesUser(user_info)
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
                    ArquivoSalvar.save();
                    ArquivoSalvar.Arquivo = file_in_memory;
                    ArquivoSalvar.save();

                    response_data = {}
                    response_data['result'] = 'Create post successful!'
                    return HttpResponse(json.dumps(response_data), content_type="application/json")
            elif request.method == 'POST' and request.POST.get('Excluir'):
                IDArquivo = request.POST.get('IDArquivo')
                ArquivoExcl = Arquivos.objects.filter(id=IDArquivo).first()
                if (ArquivoExcl.Arquivo):
                    ArquivoExcl.Arquivo.delete();
                ArquivoExcl.delete()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")


class UploadArquivoIntegracaoView(View):
    def post(self, request):
        user_info = verify_usert(request)
        if user_info and request.is_ajax():
            context = PermissoesUser(user_info)
            if request.method == 'POST' and 'Arquivo' in request.FILES:
                if (request.FILES):
                    Descricao = request.POST.get('Descricao')
                    IDIntegracao = request.POST.get('IDIntegracao')
                    IntegracaoReq = Integracao.objects.filter(id=IDIntegracao).first()
                    IDAtividade = request.POST.get('IDAtividade')
                    AtividadeReq = Atividade.objects.filter(id=IDAtividade).first()
                    file_in_memory = request.FILES['Arquivo']
                    ArquivoSalvar = ArquivosIntegracao(Integracao=IntegracaoReq, DescricaoArquivo=Descricao,
                                                       Responsavel=context["UserA1"], Atividade=AtividadeReq,
                                                       DataUpload=date.today())
                    ArquivoSalvar.save();
                    ArquivoSalvar.Arquivo = file_in_memory;
                    ArquivoSalvar.save();

                    response_data = {}
                    response_data['result'] = 'Create post successful!'
                    return HttpResponse(json.dumps(response_data), content_type="application/json")
            elif request.method == 'POST' and request.POST.get('Excluir'):
                IDArquivo = request.POST.get('IDArquivo')
                ArquivoExcl = ArquivosIntegracao.objects.filter(id=IDArquivo).first()
                if (ArquivoExcl.Arquivo):
                    ArquivoExcl.Arquivo.delete();
                ArquivoExcl.delete()
                response_data = {}
                response_data['result'] = 'Create post successful!'
                return HttpResponse(json.dumps(response_data), content_type="application/json")


class RelatoriosProgressoView(View):
    def get(self, requests):
        user_info = verify_usert(requests)
        if user_info:
            context = PermissoesUser(user_info)
            RelatForm = RelatoriosForm()
            context["RelatoriosForm"] = RelatForm
            return render(requests, 'civil/Relatorios/Progresso.html', context)
        return redirect('/')
