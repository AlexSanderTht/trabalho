from django.urls import path, include

from rest_framework import routers
# from .api_rest.viewsets import
from django.conf.urls.static import static
from django.conf import settings
from rest_framework import routers
from .api.viewsets import *
from .views import *
from django.views.generic import RedirectView
from django.conf.urls import url

route = routers.DefaultRouter()
route.register('RetornarAtividades', RetornarAtividades, 'A1CIV')
route.register('RetornarTipoDocumentoAtividade', RetornarTipoDocumentoAtividade, 'A1CIV')
route.register('RetornarEstudos', RetornarEstudos, 'A1CIV')
route.register('RetornarCalculos', RetornarCalculos, 'A1CIV')
route.register('RetornarModelos', RetornarModelos, 'A1CIV')
route.register('RetornarDocumentos', RetornarDocumentos, 'A1CIV')
route.register('RetornarStatusEstudo', RetornarStatusEstudo, 'A1CIV')
route.register('RetornarStatusCalculo', RetornarStatusCalculo, 'A1CIV')
route.register('RetornarStatusModelo', RetornarStatusModelo, 'A1CIV')
route.register('RetornarStatusDocumento', RetornarStatusDocumento, 'A1CIV')
route.register('RetornarFinalidadesAtividade', RetornarFinalidadesAtividade, 'A1CIV')
route.register('RetornarDisciplinasAtividade', RetornarDisciplinasAtividade, 'A1CIV')
route.register('RetornarStatusVerificacoes', RetornarStatusVerificacoes, 'A1CIV')
route.register('RetornarVerificacoes', RetornarVerificacoes, 'A1CIV')
route.register('RetornarProjetosReferenciaAtividade', RetornarProjetosReferenciaAtividade, 'A1CIV')
route.register('RetornarComentariosAtividade', RetornarComentariosAtividade, 'A1CIV')
route.register('RetornarHoldsAtividade', RetornarHoldsAtividade, 'A1CIV')
route.register('RetornarHoldsPorID', RetornarHoldsPorID, 'A1CIV')
route.register('RetornaOSPorID', RetornaOSPorID, 'A1CIV')
route.register('RetornarDisciplinaID', RetornarDisciplinaID, 'A1CIV')
route.register('RetornarStatusAtividade', RetornarStatusAtividade, 'A1CIV')
route.register('RetornarTipoDocumentoID', RetornarTipoDocumentoID, 'A1CIV')
route.register('RetornarFinalidadesID', RetornarFinalidadesID, 'A1CIV')
route.register('RetornarEstudosPorAtividade', RetornarEstudosPorAtividade, 'A1CIV')
route.register('RetornarCalculosPorAtividade', RetornarCalculosPorAtividade, 'A1CIV')
route.register('RetornarModelosPorAtividade', RetornarModelosPorAtividade, 'A1CIV')
route.register('RetornarDocumentosPorAtividade', RetornarDocumentosPorAtividade, 'A1CIV')
route.register('RetornarVerificacoesPorAtividade', RetornarVerificacoesPorAtividade, 'A1CIV')
route.register('RetornarUsuarios', RetornarUsuarios, 'A1CIV')
route.register('RetornaAtividadesPorID', RetornaAtividadesPorID, 'A1CIV')
route.register('RetornarLVEVerificacao', RetornarLVEVerificacao, 'A1CIV')
route.register('RetornaItemLVEPorID', RetornaItemLVEPorID, 'A1CIV')
route.register('RetornaDetalhesPreenchimentoPorIDAtividade', RetornaDetalhesPreenchimentoPorIDAtividade, 'A1CIV')
route.register('RetornaItensLVE', RetornaItensLVE, 'A1CIV')
route.register('RetornaPreenchimentosLVE', RetornaPreenchimentosLVE, 'A1CIV')
route.register('RetornaDetalhesPreenchimentoPorID', RetornaDetalhesPreenchimentoPorID, 'A1CIV')
route.register('RetornaIntegracoesPorIDAtividade', RetornaIntegracoesPorIDAtividade, 'A1CIV')
route.register('RetornaIntegracoesPorID', RetornaIntegracoesPorID, 'A1CIV')
route.register('RetornaAreasIntegracao', RetornaAreasIntegracao, 'A1CIV')
route.register('RetornaItemIntegracoesPorIDItegracao', RetornaItemIntegracoesPorIDItegracao, 'A1CIV')
route.register('RetornaItemIntegracoesPorIDUsuario', RetornaItemIntegracoesPorIDUsuario, 'A1CIV')
route.register('RetornaItensIntegracoesPorOS', RetornaItensIntegracoesPorOS, 'A1CIV')
route.register('RetornaArquivosAtividade', RetornaArquivosAtividade, 'A1CIV')
route.register('RetornaArquivosIntegracao', RetornaArquivosIntegracao, 'A1CIV')
route.register('RetornaEstudosPorUsuario', RetornaEstudosPorUsuario, 'A1CIV')
route.register('RetornaCalculosPorUsuario', RetornaCalculosPorUsuario, 'A1CIV')
route.register('RetornaModelosPorUsuario', RetornaModelosPorUsuario, 'A1CIV')
route.register('RetornaDocumentosPorUsuario', RetornaDocumentosPorUsuario, 'A1CIV')
route.register('RetornaVerificacoesPorUsuario', RetornaVerificacoesPorUsuario, 'A1CIV')
route.register('RetornaItensIntegracaoPorUsuario', RetornaItensIntegracaoPorUsuario, 'A1CIV')
route.register('RetornaStatusIntegracao', RetornaStatusIntegracao, 'A1CIV')
route.register('RetornaOSs', RetornaOSs, 'A1CIV')
route.register('RetornaIntegracaoPorUsuario', RetornaIntegracaoPorUsuario, 'A1CIV')
route.register('RetornarTDAtividades', RetornarTDAtividades, 'A1CIV')
route.register('RetornarEstudosPorOSeUsuario', RetornarEstudosPorOSeUsuario, 'A1CIV')
route.register('RetornarCalculosPorOSeUsuario', RetornarCalculosPorOSeUsuario, 'A1CIV')
route.register('RetornarModelosPorOSeUsuario', RetornarModelosPorOSeUsuario, 'A1CIV')
route.register('RetornarDocumentosPorOSeUsuario', RetornarDocumentosPorOSeUsuario, 'A1CIV')
route.register('RetornarVerificacoesPorOSeUsuario', RetornarVerificacoesPorOSeUsuario, 'A1CIV')
route.register('RetornaIntegracaoPorOS', RetornaIntegracaoPorOS, 'A1CIV')
route.register('RetornarItensIntegracaoPorOSeUsuario', RetornarItensIntegracaoPorOSeUsuario, 'A1CIV')
route.register('RetornarStatusAtividadeTds', RetornarStatusAtividadeTds, 'A1CIV')
route.register('RetornarStatusEmissao', RetornarStatusEmissao, 'A1CIV')
route.register('RetornarEmissaoPorOSeUsuario', RetornarEmissaoPorOSeUsuario, 'A1CIV')
route.register('RetornarAtividadesPorOSeUsuario', RetornarAtividadesPorOSeUsuario, 'A1CIV')


urlpatterns = [
    path('RetornarUsuariosLista/', RetornarUsuariosLista.as_view(), name='RetornarUsuariosLista'),
    path('GerenciarOrdensDeServico/', GerenciarOrdensDeServico.as_view(), name='GerenciarOrdensDeServico'),
    path('LVES/', LVEs.as_view(), name='LVEs'),
    path('PreenchimentoLVEView/', PreenchimentoLVEView.as_view(), name='PreenchimentoLVEView'),
    path('GerenciarLVEVerificacao/', GerenciarLVEVerificacao.as_view(), name='GerenciarLVEVerificacao'),
    path('AdicionarOrdemDeServico/', AdicionarOrdemDeServico.as_view(), name='AdicionarOrdemDeServico'),
    path('ApagarOrdemDeServico/<IDUSRCIV>/', ApagarOrdemDeServico.as_view(), name='ApagarOrdemDeServico'),
    path('ApagarProjetoReferencia/', ApagarProjetoReferencia.as_view(), name='ApagarProjetoReferencia'),
    path('EditarOrdemDeServico/<IDUSR>/', EditarOrdemDeServico.as_view(), name='EditarOrdemDeServico'),
    path('DetalhesAtividade/<ID>/', DetalhesAtividade.as_view(), name='DetalhesAtividade'),
    path('CadastrarAtividade/', CadastrarAtividade.as_view(), name='CadastrarAtividade'),
    path('ListaAtividades/', ListaAtividades.as_view(), name='ListaAtividades'),
    path('CriarProjetoReferencia/', CriarProjetoReferencia.as_view(), name='CriarProjetoReferencia'),
    path('CriarComentario/', CriarComentario.as_view(), name='CriarComentario'),
    path('CriarHold/', CriarHold.as_view(), name='CriarHold'),
    path('EditarHold/', EditarHold.as_view(), name='EditarHold'),
    path('ApagarComentario/', ApagarComentario.as_view(), name='ApagarComentario'),
    path('ApagarHold/', ApagarHold.as_view(), name='ApagarHold'),
    path('Estudo/<IDEst>/', Estudo.as_view(), name='Estudo'),
    path('Calculo/<IDCalculo>/', CalculoView.as_view(), name='Calculo'),
    path('Modelo/<IDModelo>/', ModeloView.as_view(), name='Modelo'),
    path('Documento/<IDDocumento>/', DocumentoView.as_view(), name='Documento'),
    path('VerificacaoModelo/<IDVerificacao>/', VerificacaoModeloView.as_view(), name='VerificacaoModelo'),
    path('VerificacaoDocumento/<IDVerificacao>/', VerificacaoDocumentoView.as_view(), name='VerificacaoDocumento'),
    path('VerificacaoDocumento/<Funcao>/<IDVerificacao>/', VerificacaoDocumentoView.as_view(),
         name='VerificacaoDocumento'),
    path('VerificacaoModelo/<Funcao>/<IDVerificacao>/', VerificacaoModeloView.as_view(), name='CorrecaoModelo'),
    path('EditarAtividade/<ID>/', EditarAtividade.as_view(), name='EditarAtividade'),
    path('RemoverAtividade/<ID>/', RemoverAtividade.as_view(), name='RemoverAtividade'),
    path('Integracao/<ID>/', IntegracaoView.as_view(), name='EditarAtividade'),
    path('MinhasAtividades/', MinhasAtividadesView.as_view(), name='MinhasAtividades'),
    path('ItemIntegracao/<IDItemIntegracao>/', ItemIntegracaoView.as_view(), name='ItemIntegracao'),
    url(r'^favicon\.ico$', RedirectView.as_view(url='/static/favicon.ico')),
    path('UploadArquivo/', UploadArquivoView.as_view(), name='UploadArquivoView'),
    path('UploadArquivoIntegracao/', UploadArquivoIntegracaoView.as_view(), name='UploadArquivoIntegracaoView'),
    path('RetornaStatusFiltradoIntegracao/<ID>/', RetornaStatusFiltradoIntegracao.as_view(),
         name='RetornaStatusIntegracao'),
    path('RelatoriosProgresso/', RelatoriosProgressoView.as_view(), name='RelatoriosProgresso'),
    path('NotasAtividades/', NotasAtividades.as_view(), name='NotasAtividades'),
    path('IndicadoresVerificacao/', IndicadoresVerificacaoView.as_view(), name='IndicadoresVerificacao'),
    path('IndicadoresVerificacaoPessoal/', IndicadoresVerificacaoPessoalView.as_view(), name='IndicadoresVerificacaoPessoalView'),
    path('RetornarUsuariosDaOS/<IDOS>/', RetornarUsuariosDaOS.as_view(), name='RetornarUsuariosDaOS'),
    path('RetornaDadosCadastroLote/<ID>/', RetornaDadosCadastroLote.as_view(), name='RetornaDadosCadastroLote'),
    path('Download/<base>/<id>/<etapa>/<arquivo>/', DownloadArquivosAtividades.as_view(), name='Download'),
    path('DownloadInt/<base>/<id>/<inte>/<etapa>/<arquivo>/', DownloadArquivosIntegracao.as_view(), name='DownloadArquivosIntegracao'),
    path('DownloadAnex/<base>/<id>/<inte>/<anex>/<etapa>/<idarq>/<arquivo>/', DownloadAnexoIntegracao.as_view(),  name='DownloadAnexoIntegracao'),
    path('DownloadReport/<NomeArquivo>/', DownloadReport.as_view(),  name='DownloadReport'),
    path('DownloadTemplateCadastroAtividades/', DownloadTemplateCadastroAtividades.as_view(),  name='DownloadTemplateCadastroAtividades'),
    path('UploadCadastroLote/', UploadCadastroLote.as_view(), name='UploadCadastroLote'),
    path('RelatoriosProgressoCadastro/<ID>/', InsertExcelLote.as_view(), name='RelatoriosProgressoCadastroView'),
    path('excel/<ID>/', RelatoriosProgressoCadastroView.as_view(), name='RelatoriosProgressoCadastroExcel'),
    path('CadastroAtividadeLoteUnico/', CadastroAtividadeLoteUnico.as_view(), name='CadastroAtividadeLoteUnico'),
    path('ExportarAtividades/', ExportarAtividades.as_view(), name='ExportarAtividades'),
    path('RetornarStatusTodasAtividadesOS/<IDOS>/', RetornarStatusTodasAtividadesOS.as_view(), name='RetornarStatusTodasAtividadesOS'),
    path('RetornaEtapasArquivos/<IDAtividade>/', RetornaEtapasArquivos.as_view(), name='RetornaEtapasArquivos'),
    path('Emissao/<IDAtividade>/', EmissaoView.as_view(), name='Emissao'),
    path('RetornaDadosNota/', RetornaDadosNota.as_view(), name='RetornaDadosNota'),
    path('ManualCivil/', ManualCivil.as_view(), name='ManualCivil'),


    path('', include(route.urls)),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)
