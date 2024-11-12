from django.urls import path, include

# from .api_rest.viewsets import
from django.conf.urls.static import static
from django.conf import settings
from rest_framework import routers
from .api.viewsets import *
from .views import *
from django.views.generic import RedirectView

route = routers.DefaultRouter()
route.register('RetornarAtividades', RetornarAtividades, 'RetornarAtividades')
route.register('RetornarTipoDocumentoAtividade', RetornarTipoDocumentoAtividade, 'RetornarTipoDocumentoAtividade')
route.register('RetornarEstudos', RetornarEstudos, 'RetornarEstudos')
route.register('RetornarCalculos', RetornarCalculos, 'RetornarCalculos')
route.register('RetornarModelos', RetornarModelos, 'RetornarModelos')
route.register('RetornarDocumentos', RetornarDocumentos, 'RetornarDocumentos')
route.register('RetornarStatusEstudo', RetornarStatusEstudo, 'RetornarStatusEstudo')
route.register('RetornarStatusCalculo', RetornarStatusCalculo, 'RetornarStatusCalculo')
route.register('RetornarStatusModelo', RetornarStatusModelo, 'RetornarStatusModelo')
route.register('RetornarStatusDocumento', RetornarStatusDocumento, 'RetornarStatusDocumento')
route.register('RetornarFinalidadesAtividade', RetornarFinalidadesAtividade, 'RetornarFinalidadesAtividade')
route.register('RetornarDisciplinasAtividade', RetornarDisciplinasAtividade, 'RetornarDisciplinasAtividade')
route.register('RetornarStatusVerificacoes', RetornarStatusVerificacoes, 'RetornarStatusVerificacoes')
route.register('RetornarVerificacoes', RetornarVerificacoes, 'RetornarVerificacoes')
route.register('RetornarProjetosReferenciaAtividade', RetornarProjetosReferenciaAtividade, 'RetornarProjetosReferenciaAtividade')
route.register('RetornarComentariosAtividade', RetornarComentariosAtividade, 'RetornarComentariosAtividade')
route.register('RetornarHoldsAtividade', RetornarHoldsAtividade, 'RetornarHoldsAtividade')
route.register('RetornarHoldsPorID', RetornarHoldsPorID, 'RetornarHoldsPorID')
route.register('RetornaOSPorID', RetornaOSPorID, 'RetornaOSPorID')
route.register('RetornarDisciplinaID', RetornarDisciplinaID, 'RetornarDisciplinaID')
route.register('RetornarStatusAtividade', RetornarStatusAtividade, 'RetornarStatusAtividade')
route.register('RetornarTipoDocumentoID', RetornarTipoDocumentoID, 'RetornarTipoDocumentoID')
route.register('RetornarFinalidadesID', RetornarFinalidadesID, 'RetornarFinalidadesID')
route.register('RetornarEstudosPorAtividade', RetornarEstudosPorAtividade, 'RetornarEstudosPorAtividade')
route.register('RetornarCalculosPorAtividade', RetornarCalculosPorAtividade, 'RetornarCalculosPorAtividade')
route.register('RetornarModelosPorAtividade', RetornarModelosPorAtividade, 'RetornarModelosPorAtividade')
route.register('RetornarDocumentosPorAtividade', RetornarDocumentosPorAtividade, 'RetornarDocumentosPorAtividade')
route.register('RetornarVerificacoesPorAtividade', RetornarVerificacoesPorAtividade, 'RetornarVerificacoesPorAtividade')
route.register('RetornarUsuarios', RetornarUsuarios, 'RetornarUsuarios')
route.register('RetornaAtividadesPorID', RetornaAtividadesPorID, 'RetornaAtividadesPorID')
route.register('RetornarLVEVerificacao', RetornarLVEVerificacao, 'RetornarLVEVerificacao')
route.register('RetornaItemLVEPorID', RetornaItemLVEPorID, 'RetornaItemLVEPorID')
route.register('RetornaDetalhesPreenchimentoPorIDAtividade', RetornaDetalhesPreenchimentoPorIDAtividade, 'RetornaDetalhesPreenchimentoPorIDAtividade')
route.register('RetornaItensLVE', RetornaItensLVE, 'RetornaItensLVE')
route.register('RetornaPreenchimentosLVE', RetornaPreenchimentosLVE, 'RetornaPreenchimentosLVE')
route.register('RetornaDetalhesPreenchimentoPorID', RetornaDetalhesPreenchimentoPorID, 'RetornaDetalhesPreenchimentoPorID')
route.register('RetornaIntegracoesPorIDAtividade', RetornaIntegracoesPorIDAtividade, 'RetornaIntegracoesPorIDAtividade')
route.register('RetornaIntegracoesPorID', RetornaIntegracoesPorID, 'RetornaIntegracoesPorID')
route.register('RetornaAreasIntegracao', RetornaAreasIntegracao, 'RetornaAreasIntegracao')
route.register('RetornaItemIntegracoesPorIDItegracao', RetornaItemIntegracoesPorIDItegracao, 'RetornaItemIntegracoesPorIDItegracao')
route.register('RetornaItemIntegracoesPorIDUsuario', RetornaItemIntegracoesPorIDUsuario, 'RetornaItemIntegracoesPorIDUsuario')
route.register('RetornaItensIntegracoesPorOS', RetornaItensIntegracoesPorOS, 'RetornaItensIntegracoesPorOS')
route.register('RetornaArquivosAtividade', RetornaArquivosAtividade, 'RetornaArquivosAtividade')
route.register('RetornaArquivosIntegracao', RetornaArquivosIntegracao, 'RetornaArquivosIntegracao')
route.register('RetornaEstudosPorUsuario', RetornaEstudosPorUsuario, 'RetornaEstudosPorUsuario')
route.register('RetornaCalculosPorUsuario', RetornaCalculosPorUsuario, 'RetornaCalculosPorUsuario')
route.register('RetornaModelosPorUsuario', RetornaModelosPorUsuario, 'RetornaModelosPorUsuario')
route.register('RetornaDocumentosPorUsuario', RetornaDocumentosPorUsuario, 'RetornaDocumentosPorUsuario')
route.register('RetornaVerificacoesPorUsuario', RetornaVerificacoesPorUsuario, 'RetornaVerificacoesPorUsuario')
route.register('RetornaItensIntegracaoPorUsuario', RetornaItensIntegracaoPorUsuario, 'RetornaItensIntegracaoPorUsuario')
route.register('RetornaStatusIntegracao', RetornaStatusIntegracao, 'RetornaStatusIntegracao')
route.register('RetornaOSs', RetornaOSs, 'RetornaOSs')
route.register('RetornaIntegracaoPorUsuario', RetornaIntegracaoPorUsuario, 'RetornaIntegracaoPorUsuario')
route.register('RetornarTDAtividades', RetornarTDAtividades, 'RetornarTDAtividades')
route.register('RetornarEstudosPorOSeUsuario', RetornarEstudosPorOSeUsuario, 'RetornarEstudosPorOSeUsuario')
route.register('RetornarCalculosPorOSeUsuario', RetornarCalculosPorOSeUsuario, 'RetornarCalculosPorOSeUsuario')
route.register('RetornarModelosPorOSeUsuario', RetornarModelosPorOSeUsuario, 'RetornarModelosPorOSeUsuario')
route.register('RetornarDocumentosPorOSeUsuario', RetornarDocumentosPorOSeUsuario, 'RetornarDocumentosPorOSeUsuario')
route.register('RetornarVerificacoesPorOSeUsuario', RetornarVerificacoesPorOSeUsuario, 'RetornarVerificacoesPorOSeUsuario')
route.register('RetornaIntegracaoPorOS', RetornaIntegracaoPorOS, 'RetornaIntegracaoPorOS')
route.register('RetornarItensIntegracaoPorOSeUsuario', RetornarItensIntegracaoPorOSeUsuario, 'RetornarItensIntegracaoPorOSeUsuario')
route.register('RetornarStatusAtividadeTds', RetornarStatusAtividadeTds, 'RetornarStatusAtividadeTds')
route.register('RetornarStatusEmissao', RetornarStatusEmissao, 'RetornarStatusEmissao')
route.register('RetornarEmissaoPorOSeUsuario', RetornarEmissaoPorOSeUsuario, 'RetornarEmissaoPorOSeUsuario')
route.register('RetornarAtividadesPorOSeUsuario', RetornarAtividadesPorOSeUsuario, 'RetornarAtividadesPorOSeUsuario')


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
    # url(r'^favicon\.ico$', RedirectView.as_view(url='/static/favicon.ico')),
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
    path('', include(route.urls)),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)
