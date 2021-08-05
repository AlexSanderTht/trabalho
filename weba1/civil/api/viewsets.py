from rest_framework import viewsets, generics
from ..models import *
from .serializers import *
from ..validarUser import *
from rest_framework.response import Response
from rest_framework.views import APIView
import openpyxl


class RetornarAtividades(viewsets.ModelViewSet):
    serializer_class = AtividadesSerializer

    def get_queryset(self):
        OSr = self.request.query_params.get('os')
        idos = -1
        for x in OrdemServico.objects.all():
            if(x.OS == OSr):
                idos = x.id
                break
        OrdemSer = OrdemServico.objects.filter(id=idos).first()
        queryset = Atividade.objects.filter(OS=OrdemSer)
        return queryset


class RetornarTDAtividades(viewsets.ModelViewSet):
    serializer_class = AtividadesSerializer

    def get_queryset(self):
        queryset = Atividade.objects.all()
        return queryset


class RetornarTipoDocumentoAtividade(viewsets.ModelViewSet):
    serializer_class = TipoDocumentoSerializer

    def get_queryset(self):
        queryset = TipoDocumentoAtividade.objects
        return queryset


class RetornarEstudos(viewsets.ModelViewSet):
    serializer_class = EstudosSerializer

    def get_queryset(self):
        OSr = self.request.query_params.get('os')
        idos = -1
        for x in OrdemServico.objects.all():
            if (x.OS == OSr):
                idos = x.id
                break
        OrdemSer = OrdemServico.objects.filter(id=idos)[0]
        queryset = ConceitoEstudo.objects.filter(OS=OrdemSer)
        return queryset


class RetornarCalculos(viewsets.ModelViewSet):
    serializer_class = CalculosSerializer
    def get_queryset(self):

        OSr = self.request.query_params.get('os')
        for x in OrdemServico.objects.all():
            if (x.OS == OSr):
                idos = x.id
                break
        OrdemSer = OrdemServico.objects.filter(id=idos)[0]
        queryset = Calculo.objects.filter(OS=OrdemSer)
        return queryset


class RetornarModelos(viewsets.ModelViewSet):
    serializer_class = ModelosSerializer

    def get_queryset(self):
        OSr = self.request.query_params.get('os')
        for x in OrdemServico.objects.all():
            if (x.OS == OSr):
                idos = x.id
                break
        OrdemSer = OrdemServico.objects.filter(id=idos)[0]
        queryset = Modelo.objects.filter(OS=OrdemSer)
        return queryset


class RetornarDocumentos(viewsets.ModelViewSet):
    serializer_class = DocumentosSerializer

    def get_queryset(self):
        OSr = self.request.query_params.get('os')
        for x in OrdemServico.objects.all():
            if (x.OS == OSr):
                idos = x.id
                break
        OrdemSer = OrdemServico.objects.filter(id=idos)[0]
        queryset = Documento.objects.filter(OS=OrdemSer)
        return queryset


class RetornarStatusEstudo(viewsets.ModelViewSet):
    serializer_class = StatusEstudoSerializer

    def get_queryset(self):
        queryset = StatusConceitoEstudo.objects
        return queryset


class RetornarStatusCalculo(viewsets.ModelViewSet):
    serializer_class = StatusCalculoSerializer

    def get_queryset(self):
        queryset = StatusCalculo.objects
        return queryset


class RetornarStatusModelo(viewsets.ModelViewSet):
    serializer_class = StatusModeloSerializer

    def get_queryset(self):
        queryset = StatusModelo.objects
        return queryset


class RetornarStatusDocumento(viewsets.ModelViewSet):
    serializer_class = StatusDocumentoSerializer

    def get_queryset(self):
        queryset = StatusDocumento.objects
        return queryset


class RetornarFinalidadesAtividade(viewsets.ModelViewSet):
    serializer_class = TiposFinalidadeSerializer

    def get_queryset(self):
        queryset = FinalidadeAtividade.objects
        return queryset


class RetornarDisciplinasAtividade(viewsets.ModelViewSet):
    serializer_class = TiposDisciplinaSerializer

    def get_queryset(self):
        queryset = Disciplina.objects
        return queryset


class RetornarStatusVerificacoes(viewsets.ModelViewSet):
    serializer_class = StatusVerificacoesSerializer

    def get_queryset(self):
        queryset = StatusVerificacao.objects.all()
        return queryset


class RetornarVerificacoes(viewsets.ModelViewSet):
    serializer_class = VerificacoesSerializer

    def get_queryset(self):
        OSr = self.request.query_params.get('os')
        for x in OrdemServico.objects.all():
            if (x.OS == OSr):
                idos = x.id
                break
        OrdemSer = OrdemServico.objects.filter(id=idos)[0]
        queryset = Verificacao.objects.filter(OS=OrdemSer)
        return queryset


class RetornarProjetosReferenciaAtividade(viewsets.ModelViewSet):
    serializer_class = ProjetoReferenciaSerializer

    def get_queryset(self):
        AtividadeID = self.request.query_params.get('id')
        queryset = ProjetoReferencia.objects.filter(Atividade=AtividadeID)
        return queryset


class RetornarComentariosAtividade(viewsets.ModelViewSet):
    serializer_class = ComentariosSerializer

    def get_queryset(self):
        AtividadeID = self.request.query_params.get('id')
        queryset = ComentarioAtividade.objects.filter(Atividade=AtividadeID)
        return queryset


class RetornarHoldsAtividade(viewsets.ModelViewSet):
    serializer_class = HoldsSerializer

    def get_queryset(self):
        AtividadeID = self.request.query_params.get('id')
        queryset = Hold.objects.filter(Atividade=AtividadeID)
        return queryset


class RetornarHoldsPorID(viewsets.ModelViewSet):
    serializer_class = HoldsSerializer

    def get_queryset(self):
        IDHold = self.request.query_params.get('id')
        queryset = Hold.objects.filter(id=IDHold)
        return queryset


class RetornaOSPorID(viewsets.ModelViewSet):
    serializer_class = OSSerializer

    def get_queryset(self):
        ID = self.request.query_params.get('id')
        queryset = OrdemServico.objects.filter(id=ID)
        return queryset


class RetornaOSs(viewsets.ModelViewSet):
    serializer_class = OSSerializer

    def get_queryset(self):
        queryset = OrdemServico.objects.all()
        return queryset


class RetornarDisciplinaID(viewsets.ModelViewSet):
    serializer_class = TiposDisciplinaSerializer

    def get_queryset(self):
        ID = self.request.query_params.get('id')
        queryset = Disciplina.objects.filter(id=ID)
        return queryset


class RetornarTipoDocumentoID(viewsets.ModelViewSet):
    serializer_class = TipoDocumentoSerializer

    def get_queryset(self):
        ID = self.request.query_params.get('id')
        queryset = TipoDocumentoAtividade.objects.filter(id=ID)
        return queryset


class RetornarFinalidadesID(viewsets.ModelViewSet):
    serializer_class = TiposFinalidadeSerializer

    def get_queryset(self):
        ID = self.request.query_params.get('id')
        queryset = FinalidadeAtividade.objects.filter(id=ID)
        return queryset


class RetornarStatusAtividade(viewsets.ModelViewSet):
    serializer_class = StatusAtividadeSerializer

    def get_queryset(self):
        ID = self.request.query_params.get('id')
        AtividadeID = self.request.query_params.get('atividade')
        Holds = Hold.objects.filter(Atividade=AtividadeID)
        queryset = []
        Todos_Hold_OK = True
        for hld in Holds:
            QtdCharComentHoldResolvido = 0
            QtdCharComentEmitdComHold = 0
            if(hld.ComentariosHoldResolvido): QtdCharComentHoldResolvido=len(hld.ComentariosHoldResolvido.strip())
            if (hld.ComentariosEmitidoComHold): QtdCharComentEmitdComHold = len(hld.ComentariosEmitidoComHold.strip())
            if (QtdCharComentHoldResolvido == 0 and QtdCharComentEmitdComHold == 0):
                Todos_Hold_OK = False
        if(Todos_Hold_OK):
            queryset = StatusAtividade.objects.filter(id=ID)
        else:
            hld = StatusAtividade(Status='Hold')
            queryset.append(hld)
        return queryset


class RetornaEtapasArquivos(generics.ListAPIView):
    serializer_class = EtapasArquivosAtividadeSerializer
    lookup_id = "IDAtividade"

    def get_queryset(self):
        IDAtiv = self.kwargs.get(self.lookup_id)
        AtividadeSel = Atividade.objects.get(id=IDAtiv)
        ArquivosAtiv = Arquivos.objects.filter(Atividade=AtividadeSel)
        queryset = []
        for Arq in ArquivosAtiv:
            queryset.append({"Etapa": Arq.EtapaArquivo})
        return queryset


class RetornarStatusTodasAtividadesOS(generics.ListAPIView):
    serializer_class = StatusAtivFiltradoSerializer
    lookup_id = "IDOS"

    def get_queryset(self):
        IDOS = self.kwargs.get(self.lookup_id)
        for x in OrdemServico.objects.all():
            if (x.OS == IDOS):
                idos = x.id
                break
        OS = OrdemServico.objects.get(id=idos)
        Atividades = Atividade.objects.filter(OS=OS)
        queryset = []

        for Ativ in Atividades:
            Holds = Hold.objects.filter(Atividade=Ativ)
            Todos_Hold_OK = True
            for hld in Holds:
                QtdCharComentHoldResolvido = 0
                QtdCharComentEmitdComHold = 0
                if(hld.ComentariosHoldResolvido): QtdCharComentHoldResolvido=len(hld.ComentariosHoldResolvido.strip())
                if (hld.ComentariosEmitidoComHold): QtdCharComentEmitdComHold = len(hld.ComentariosEmitidoComHold.strip())
                if (QtdCharComentHoldResolvido == 0 and QtdCharComentEmitdComHold == 0):
                    Todos_Hold_OK = False
            if(Todos_Hold_OK):
                queryset.append({"IDAtividade":Ativ.id, "Status": Ativ.Status.Status })
            else:
                queryset.append({"IDAtividade":Ativ.id, "Status": "Hold" })
        return queryset


class RetornarStatusAtividadeTds(viewsets.ModelViewSet):
    serializer_class = StatusAtividadeSerializer

    def get_queryset(self):
        queryset = StatusAtividade.objects.all()
        return queryset


class RetornarStatusEmissao(viewsets.ModelViewSet):
    serializer_class = StatusEmissaoSerializer

    def get_queryset(self):
        queryset = StatusEmissao.objects.all()
        return queryset


class RetornarEstudosPorAtividade(viewsets.ModelViewSet):
    serializer_class = EstudosSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        queryset = ConceitoEstudo.objects.filter(Atividade=IDA)
        return queryset


class RetornarCalculosPorAtividade(viewsets.ModelViewSet):
    serializer_class = CalculosSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        queryset = Calculo.objects.filter(Atividade=IDA)
        return queryset


class RetornarModelosPorAtividade(viewsets.ModelViewSet):
    serializer_class = ModelosSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        queryset = Modelo.objects.filter(Atividade=IDA)
        return queryset


class RetornarDocumentosPorAtividade(viewsets.ModelViewSet):
    serializer_class = DocumentosSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        queryset = Documento.objects.filter(Atividade=IDA)
        return queryset


class RetornarVerificacoesPorAtividade(viewsets.ModelViewSet):
    serializer_class = VerificacoesSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        queryset = Verificacao.objects.filter(Atividade=IDA)
        return queryset


class RetornarUsuarios(viewsets.ModelViewSet):
    serializer_class = UsuariosSerializer

    def get_queryset(self):
        queryset = Usuario.objects
        return queryset


class RetornaAtividadesPorID(viewsets.ModelViewSet):
    serializer_class = AtividadesSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        queryset = Atividade.objects.filter(id=IDA)
        return queryset


class RetornarLVEVerificacao(viewsets.ModelViewSet):
    serializer_class = LVEVerificacaoSerializer

    def get_queryset(self):
        if(self.request.query_params.get('ID')):
            ID = self.request.query_params.get('ID')
            queryset = LVEVerificacao.objects.filter(id=ID)
            return queryset
        else:
            Disciplin = self.request.query_params.get('Disciplina')
            TipoVerifica = self.request.query_params.get('TipoVerifica')
            DisciplinaSelecionada = Disciplina.objects.filter(Nome=Disciplin)[0]
            TipoVerificacaoSelecionado = TipoVerificacao.objects.get(Nome=TipoVerifica)
            if(self.request.query_params.get('VerificarDisc') == 'true'):
                queryset = LVEVerificacao.objects.filter(TipoVerificacao=TipoVerificacaoSelecionado, Disciplina=DisciplinaSelecionada)
            else:
                queryset = LVEVerificacao.objects.filter(TipoVerificacao=TipoVerificacaoSelecionado)
            return queryset


class RetornaItemLVEPorID(viewsets.ModelViewSet):
    serializer_class = ItemLVEVerificacaoSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        queryset = ItemLVEVerificacao.objects.filter(LVEVerificacao=IDA).order_by('Selecao', 'Grupo','Nome')
        return queryset


class RetornaItensLVE(viewsets.ModelViewSet):
    serializer_class = ItemLVEVerificacaoSerializer

    def get_queryset(self):
        queryset = ItemLVEVerificacao.objects.all()
        return queryset


class RetornaDetalhesPreenchimentoPorIDAtividade(viewsets.ModelViewSet):
    serializer_class = DetalhesPreenchimentoSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        IDModelo = self.request.query_params.get('IDModelo')
        IDCalculo = self.request.query_params.get('IDCalculo')
        IDDocumento = self.request.query_params.get('IDDocumento')
        if(IDModelo):
            VerificacaoMod = Verificacao.objects.filter(Atividade=IDA, Modelo=IDModelo).first()
            queryset = DetalhesPreenchimento.objects.filter(Atividade=IDA, Verificacao=VerificacaoMod)
            return queryset
        if (IDCalculo):
            VerificacaoCalc = Verificacao.objects.filter(Atividade=IDA, Calculo=IDCalculo).first()
            queryset = DetalhesPreenchimento.objects.filter(Atividade=IDA, Verificacao=VerificacaoCalc)
            return queryset
        if (IDDocumento):
            VerificacaoDocumento = Verificacao.objects.filter(Atividade=IDA, Documento=IDDocumento).first()
            queryset = DetalhesPreenchimento.objects.filter(Atividade=IDA, Verificacao=VerificacaoDocumento)
            return queryset
        return DetalhesPreenchimento.objects.none()


class RetornaDetalhesPreenchimentoPorID(viewsets.ModelViewSet):
    serializer_class = DetalhesPreenchimentoSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        return DetalhesPreenchimento.objects.filter(id=IDA)


class RetornaPreenchimentosLVE(viewsets.ModelViewSet):
    serializer_class = PreenchimentoLVESerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('id')
        DetalhesPreenchimentoReq = DetalhesPreenchimento.objects.filter(id = IDA).first()
        queryset = PreenchimentoLVE.objects.filter(DetalhesPreenchimento=DetalhesPreenchimentoReq)
        return queryset


class RetornaIntegracoesPorIDAtividade(viewsets.ModelViewSet):
    serializer_class = IntegracaoSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('IDA')
        return Integracao.objects.filter(Atividade=IDA)


class RetornaIntegracoesPorID(viewsets.ModelViewSet):
    serializer_class = IntegracaoSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('IDA')
        return Integracao.objects.filter(id=IDA)


class RetornaItensIntegracoesPorOS(viewsets.ModelViewSet):
    serializer_class = ItemIntegracaoSerializer

    def get_queryset(self):
        OS = self.request.query_params.get('os')
        for x in OrdemServico.objects.all():
            if (x.OS == OS):
                idos = x.id
                break
        OrdemServicoReq = OrdemServico.objects.filter(id=idos).first()
        queryset = Integracao.objects.none()
        AtividadesReq = Atividade.objects.filter(OS=OrdemServicoReq)
        for Atividadet in AtividadesReq:
            queryset|=ItemIntegracao.objects.filter(Atividade=Atividadet)
        return queryset


class RetornaAreasIntegracao(viewsets.ModelViewSet):
    serializer_class = DisciplinaIntegracaoSerializer

    def get_queryset(self):
        return DisciplinaIntegracao.objects.all()


class RetornaStatusIntegracao(viewsets.ModelViewSet):
    serializer_class = StatusIntegracaoSerializer

    def get_queryset(self):
        return StatusIntegracao.objects.all()


class RetornarUsuariosLista(generics.ListAPIView):
    queryset = RetornaUsuarios()
    serializer_class = UsersSerializer


class RetornaItemIntegracoesPorIDItegracao(viewsets.ModelViewSet):
    serializer_class = ItemIntegracaoSerializer

    def get_queryset(self):
        IDA = self.request.query_params.get('IDA')
        ItensRetornar = ItemIntegracao.objects.filter(Integracao=IDA)
        for it in ItensRetornar:
            it.DataPrazoIntegracao = it.Integracao.DataPrazoIntegracao
            it.OS = it.Atividade.OS
        return ItensRetornar


class RetornaItemIntegracoesPorIDUsuario(viewsets.ModelViewSet):
    serializer_class = ItemIntegracaoSerializer

    def get_queryset(self):
        Usuario = self.request.query_params.get('Usuario')
        StatusItem = StatusIntegracao.objects.filter(Status="Aguardando Resposta").first()
        ItensRetornar = ItemIntegracao.objects.filter(Responsavel=Usuario, StatusIntegracao=StatusItem)
        for it in ItensRetornar:
            it.DataPrazoIntegracao = it.Integracao.DataPrazoIntegracao
            it.OS = it.Atividade.OS
        return ItensRetornar


class RetornaArquivosAtividade(viewsets.ModelViewSet):
    serializer_class = ArquivosSerializer

    def get_queryset(self):
        IDAtividade = self.request.query_params.get('IDAtividade')
        Etapa = self.request.query_params.get('Etapa')
        return Arquivos.objects.filter(Atividade=IDAtividade, EtapaArquivo=Etapa)


class RetornaArquivosIntegracao(viewsets.ModelViewSet):
    serializer_class = ArquivosIntegracaoSerializer

    def get_queryset(self):
        IDIntegracao = self.request.query_params.get('IDIntegracao')
        return ArquivosIntegracao.objects.filter(Integracao=IDIntegracao)


class RetornaEstudosPorUsuario(viewsets.ModelViewSet):
    serializer_class = EstudosSerializer

    def get_queryset(self):
        Usuario = self.request.query_params.get('Usuario')
        SemConcluidos = self.request.query_params.get('SemConcluidos')
        if(SemConcluidos == 'true'):
            StatusConcluido = StatusConceitoEstudo.objects.filter(NomeStatus="Concluído").first()
            return ConceitoEstudo.objects.filter(Responsavel=Usuario).exclude(Status=StatusConcluido)
        else:
            return ConceitoEstudo.objects.filter(Responsavel=Usuario)


class RetornaCalculosPorUsuario(viewsets.ModelViewSet):
    serializer_class = CalculosSerializer

    def get_queryset(self):
        Usuario = self.request.query_params.get('Usuario')
        SemConcluidos = self.request.query_params.get('SemConcluidos')
        if(SemConcluidos == 'true'):
            StatusConcluido = StatusCalculo.objects.filter(NomeStatus="Concluído").first()
            return Calculo.objects.filter(Responsavel=Usuario).exclude(Status=StatusConcluido)
        else:
            return Calculo.objects.filter(Responsavel=Usuario)


class RetornaModelosPorUsuario(viewsets.ModelViewSet):
    serializer_class = ModelosSerializer

    def get_queryset(self):
        Usuario = self.request.query_params.get('Usuario')
        SemConcluidos = self.request.query_params.get('SemConcluidos')
        if(SemConcluidos == 'true'):
            StatusConcluido = StatusModelo.objects.filter(NomeStatus="Concluído").first()
            return Modelo.objects.filter(Responsavel=Usuario).exclude(Status=StatusConcluido)
        else:
            return Modelo.objects.filter(Responsavel=Usuario)


class RetornaDocumentosPorUsuario(viewsets.ModelViewSet):
    serializer_class = DocumentosSerializer

    def get_queryset(self):
        Usuario = self.request.query_params.get('Usuario')
        SemConcluidos = self.request.query_params.get('SemConcluidos')
        if(SemConcluidos == 'true'):
            StatusConcluido = StatusDocumento.objects.filter(NomeStatus="Concluído").first()
            return Documento.objects.filter(Responsavel=Usuario).exclude(Status=StatusConcluido)
        else:
            return Documento.objects.filter(Responsavel=Usuario)


class RetornaVerificacoesPorUsuario(viewsets.ModelViewSet):
    serializer_class = VerificacoesSerializer

    def get_queryset(self):
        Usuario = self.request.query_params.get('Usuario')
        SemConcluidos = self.request.query_params.get('SemConcluidos')
        if(SemConcluidos == 'true'):
            StatusConcluido = StatusVerificacao.objects.filter(NomeStatus="Correção Aprovada").first()
            return Verificacao.objects.filter(Responsavel=Usuario).exclude(Status=StatusConcluido)
        else:
            return Verificacao.objects.filter(Responsavel=Usuario)


class RetornaItensIntegracaoPorUsuario(viewsets.ModelViewSet):
    serializer_class = ItemIntegracaoSerializer

    def get_queryset(self):
        Usuario = self.request.query_params.get('Usuario')
        SemConcluidos = self.request.query_params.get('SemConcluidos')
        ItensRetornar = ItemIntegracao.objects.filter(Responsavel=Usuario)
        for it in ItensRetornar:
            it.DataPrazoIntegracao = it.Integracao.DataPrazoIntegracao
            it.OS = it.Atividade.OS
        return ItensRetornar


class RetornaStatusFiltradoIntegracao(generics.ListAPIView):
    serializer_class = StatusIntegracaoFiltroSerializer
    lookup_id = "ID"

    def get_queryset(self):
        IDIntegracao = self.kwargs.get(self.lookup_id)
        queryset = RetornaStatusIDAtividade(IDIntegracao)
        return queryset


class RetornaIntegracaoPorUsuario(viewsets.ModelViewSet):
    serializer_class = IntegracaoSerializer

    def get_queryset(self):
        Usuario = self.request.query_params.get('Usuario')
        SemConcluidos = self.request.query_params.get('SemConcluidos')
        IntegracoesRet = Integracao.objects.filter(Responsavel=Usuario)
        IntsComStatus = Integracao.objects.none()
        for int in IntegracoesRet:
            int.StatusAutomatico = RetornaStatusIDAtividade(int.Atividade)[0]["Status"]
            int.OS = int.Atividade.OS
        return IntegracoesRet


def RetornaStatusIDAtividade(ID):
    ArrRet = []
    Itens = ItemIntegracao.objects.filter(Atividade=ID)
    StatusRetr = "Não Iniciado"
    contagemAprovados = 0
    for x in Itens:
        Stat = StatusIntegracao.objects.filter(id=x.StatusIntegracao.id).first()
        if(Stat.Status=="Aprovado"):
            contagemAprovados+=1
        elif(Stat.Status=="Reprovado"):
            StatusRetr="Integr. Reprovada"
            break
        else:
            StatusRetr = "Aguard. Aprovações"
    if(contagemAprovados == Itens.count() and contagemAprovados != 0):
        StatusRetr = "Integr. Aprovadas"

    ArrRet.append({"Status": StatusRetr})
    return ArrRet


class RetornarUsuariosDaOS(generics.ListAPIView):
    serializer_class = UsersSerializer
    lookup_id = "IDOS"

    def get_queryset(self):
        IDOS = self.kwargs.get(self.lookup_id)
        queryset = RetornaUsuariosDaOS(IDOS)
        return queryset


def RetornaUsuariosDaOS(IDOS):
    ArrRet = []
    UsuariosL = RetornaUsuarios() #Usuario
    OSRet = OrdemServico.objects.filter(id=IDOS).first()
    Calculos = Calculo.objects.filter(OS=OSRet)
    ConceitoEstudos = ConceitoEstudo.objects.filter(OS=OSRet)
    Documentos = Documento.objects.filter(OS=OSRet)
    Integracoes = Integracao.objects.filter(OS=OSRet)
    Modelos = Modelo.objects.filter(OS=OSRet)
    Verificacoes = Modelo.objects.filter(OS=OSRet)

    for x in Calculos:
        if(x.Responsavel not in ArrRet):
            ArrRet.append(x.Responsavel)

    for x in ConceitoEstudos:
        if(x.Responsavel not in ArrRet):
            ArrRet.append(x.Responsavel)

    for x in Documentos:
        if(x.Responsavel not in ArrRet):
            ArrRet.append(x.Responsavel)

    for x in Integracoes:
        if(x.Responsavel not in ArrRet):
            ArrRet.append(x.Responsavel)

    for x in Modelos:
        if(x.Responsavel not in ArrRet):
            ArrRet.append(x.Responsavel)

    for x in Verificacoes:
        if(x.Responsavel not in ArrRet):
            ArrRet.append(x.Responsavel)

    ArrRetUsers = []
    ArrRetUsers.append({'Nome': 'Todos', 'Email': 'Todos', 'Usuario': 'Todos', 'Iniciais': 'Todos'})
    for x in ArrRet:
        User = list(filter(lambda person: person['Usuario'] == x, UsuariosL))
        if(len(User) > 0):
            ArrRetUsers.append(User[0])

    return ArrRetUsers


class RetornarEstudosPorOSeUsuario(viewsets.ModelViewSet):
    serializer_class = EstudosSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        OrdemSer = OrdemServico.objects.filter(id=IDOS).first()
        if(UsuarioA1 == "Todos"):
            queryset = ConceitoEstudo.objects.filter(OS=OrdemSer)
        else:
            queryset = ConceitoEstudo.objects.filter(OS=OrdemSer, Responsavel=UsuarioA1)
        return queryset


class RetornarEmissaoPorOSeUsuario(viewsets.ModelViewSet):
    serializer_class = AtividadesSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        OrdemSer = OrdemServico.objects.filter(id=IDOS).first()
        if(UsuarioA1 == "Todos"):
            queryset = Atividade.objects.filter(OS=OrdemSer)
        else:
            queryset = Atividade.objects.filter(OS=OrdemSer, ResponsavelEmissao=UsuarioA1)
        return queryset


class RetornarAtividadesPorOSeUsuario(viewsets.ModelViewSet):
    serializer_class = AtividadesSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        OrdemSer = OrdemServico.objects.filter(id=IDOS).first()
        if(UsuarioA1 == "Todos"):
            queryset = Atividade.objects.filter(OS=OrdemSer)
        else:
            queryset = Atividade.objects.filter(OS=OrdemSer, ResponsavelEmissao=UsuarioA1)
        return queryset


class RetornarCalculosPorOSeUsuario(viewsets.ModelViewSet):
    serializer_class = CalculosSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        OrdemSer = OrdemServico.objects.filter(id=IDOS).first()
        if(UsuarioA1 == "Todos"):
            queryset = Calculo.objects.filter(OS=OrdemSer)
        else:
            queryset = Calculo.objects.filter(OS=OrdemSer, Responsavel=UsuarioA1)
        return queryset


class RetornarModelosPorOSeUsuario(viewsets.ModelViewSet):
    serializer_class = ModelosSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        OrdemSer = OrdemServico.objects.filter(id=IDOS).first()
        if(UsuarioA1 == "Todos"):
            queryset = Modelo.objects.filter(OS=OrdemSer)
        else:
            queryset = Modelo.objects.filter(OS=OrdemSer, Responsavel=UsuarioA1)
        return queryset


class RetornarDocumentosPorOSeUsuario(viewsets.ModelViewSet):
    serializer_class = DocumentosSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        OrdemSer = OrdemServico.objects.filter(id=IDOS).first()
        if(UsuarioA1 == "Todos"):
            queryset = Documento.objects.filter(OS=OrdemSer)
        else:
            queryset = Documento.objects.filter(OS=OrdemSer, Responsavel=UsuarioA1)
        return queryset


class RetornarVerificacoesPorOSeUsuario(viewsets.ModelViewSet):
    serializer_class = VerificacoesSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        OrdemSer = OrdemServico.objects.filter(id=IDOS).first()

        if(UsuarioA1 == "Todos"):
            if (self.request.query_params.get('CalcularNota')):
                Verifs =  Verificacao.objects.filter(OS=OrdemSer)
                for verif in Verifs:
                    verif.CalcularNota()
                queryset = Verifs
            else:
                queryset = Verificacao.objects.filter(OS=OrdemSer)
        else:
            if (self.request.query_params.get('CalcularNota')):
                Verifs = Verificacao.objects.filter(OS=OrdemSer, Responsavel=UsuarioA1)
                for verif in Verifs:
                    verif.CalcularNota()
                queryset = Verifs
            else:
                queryset = Verificacao.objects.filter(OS=OrdemSer, Responsavel=UsuarioA1)
        return queryset


class RetornaIntegracaoPorOS(viewsets.ModelViewSet):
    serializer_class = IntegracaoSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        ListIDs = []
        if (UsuarioA1 == "Todos"):
            for x in Integracao.objects.all():
                Ativ = Atividade.objects.filter(id=x.Atividade.id).first()
                if Ativ.OS.id == int(IDOS):
                    ListIDs.append(x.id)
        else:
            for x in Integracao.objects.all():
                Ativ = Atividade.objects.filter(id=x.Atividade.id).first()
                if (Ativ.OS.id == int(IDOS) and x.Responsavel==UsuarioA1):
                    ListIDs.append(x.id)
        IntegracoesRet = Integracao.objects.filter(id__in=ListIDs)


        for inte in IntegracoesRet:
            inte.StatusAutomatico = RetornaStatusIDAtividade(inte.Atividade)[0]["Status"]
            inte.OS = inte.Atividade.OS
            if inte.StatusAutomatico == "Integr. Aprovadas":
                inte.DataConclusao = ItemIntegracao.objects.filter(Integracao=inte).order_by('-DataPreenchimento').first().DataPreenchimento

        return IntegracoesRet


class RetornarItensIntegracaoPorOSeUsuario(viewsets.ModelViewSet):
    serializer_class = ItemIntegracaoSerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('OS')
        UsuarioA1 = self.request.query_params.get('Usuario')
        ListIDs = []
        if (UsuarioA1 == "Todos"):
            for x in ItemIntegracao.objects.all():
                Ativ = Atividade.objects.filter(id=x.Atividade.id).first()
                if Ativ.OS.id == int(IDOS):
                    ListIDs.append(x.id)
        else:
            for x in ItemIntegracao.objects.all():
                Ativ = Atividade.objects.filter(id=x.Atividade.id).first()
                if (Ativ.OS.id == int(IDOS) and x.Responsavel == UsuarioA1):
                    ListIDs.append(x.id)

        IntegracoesRet = ItemIntegracao.objects.filter(id__in=ListIDs)
        for inte in IntegracoesRet:
            inte.OS = inte.Atividade.OS

        return IntegracoesRet


class RetornaDadosCadastroLote(generics.ListAPIView):
    serializer_class = CadastroLoteSerializer
    lookup_id = "ID"

    def get_queryset(self):
        ID = self.kwargs.get(self.lookup_id)

        CadastroLote = CadastroAtividadeLote.objects.get(id=ID)
        excel_file = CadastroLote.ArquivoExcel

        try:
            directory = folder + ArquivoCadastroLote(CadastroLote, file_name)
            wb = openpyxl.load_workbook(directory, data_only=True)
        except:
            return []

        Dados = []
        worksheet = wb[wb.sheetnames[0]]
        NumeroLinha = 11
        NumeroColuna = 1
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
            DadosLinha["Erros_Insert"] = worksheet.cell(row=NumeroLinha, column=34).value
            print(DadosLinha)
            Dados.append(DadosLinha)
            NumeroLinha += 1
            Cell = worksheet.cell(row=NumeroLinha, column=NumeroColuna)

        return Dados


class RetornaDadosNota(generics.ListAPIView):
    serializer_class = IndicadorLVESerializer

    def get_queryset(self):
        IDOS = self.request.query_params.get('IDOS')
        IDLVE = self.request.query_params.get('IDLVE')
        UsuarioA1 = self.request.query_params.get('Usuario')
        Filtrar = self.request.query_params.get('Filtrar')
        DataDe = self.request.query_params.get('DataDe')
        DataAte = self.request.query_params.get('DataAte')
        if(IDOS != "Todas"):
            OS = OrdemServico.objects.filter(id=IDOS).first()
        if(Filtrar == "true"):
            DetalhesLVE = DetalhesPreenchimento.objects.filter(LVEVerificacao=IDLVE, DataCadastro__gte=DataDe, DataCadastro__lte= DataAte)
        else:
            DetalhesLVE = DetalhesPreenchimento.objects.filter(LVEVerificacao=IDLVE)

        DetalhesFiltrados = []
        DetalhesFiltradosTodos = []

        for x in DetalhesLVE:
            if(IDOS=="Todas" or x.Atividade.OS == OS):#Preenche a tabela de todos e só do usuário ao  mesmo tempo
                DetalhesFiltradosTodos.append(x)
                if (UsuarioA1 != "Todos"):
                    if (x.Verificacao.Modelo):
                           if(x.Verificacao.Modelo.Responsavel == UsuarioA1):
                               DetalhesFiltrados.append(x)
                    if (x.Verificacao.Documento):
                           if (x.Verificacao.Documento.Responsavel == UsuarioA1):
                               DetalhesFiltrados.append(x)

        Dados = []
        for x in DetalhesFiltrados:
            Preenchimentos = PreenchimentoLVE.objects.filter(DetalhesPreenchimento=x)
            for preen in Preenchimentos:
                Achou = False
                for Dt in Dados:
                    if(Dt["Nome"]==preen.Nome and Dt["Grupo"]==preen.Grupo and Dt["Selecao"]==preen.Selecao):
                        Achou = True
                        if (preen.ValorVerificacao != 'Ⱥ' and preen.ValorVerificacao != None):
                            Dt["QuantidadeTotalUser"] +=1
                        if(preen.ValorVerificacao == 'Х'):
                            Dt["QuantidadeErrosUser"] += 1
                        break
                if(Achou == False):
                    if (preen.ValorVerificacao == 'Х'):
                        Dados.append({"Nome": preen.Nome,"Grupo": preen.Grupo,"Selecao":preen.Selecao, "QuantidadeErrosUser":1, "QuantidadeTotalUser":1, "QuantidadeTotalTodos":0, "QuantidadeErrosTodos": 0 })
                    elif (preen.ValorVerificacao != 'Ⱥ' and preen.ValorVerificacao != None):
                        Dados.append({"Nome": preen.Nome, "Grupo": preen.Grupo, "Selecao": preen.Selecao, "QuantidadeErrosUser": 0, "QuantidadeTotalUser": 1, "QuantidadeTotalTodos":0, "QuantidadeErrosTodos": 0})
                    else:
                        Dados.append({"Nome": preen.Nome, "Grupo": preen.Grupo, "Selecao": preen.Selecao, "QuantidadeErrosUser": 0, "QuantidadeTotalUser": 0, "QuantidadeTotalTodos":0, "QuantidadeErrosTodos": 0})

        for x in DetalhesFiltradosTodos:
            Preenchimentos = PreenchimentoLVE.objects.filter(DetalhesPreenchimento=x)
            for preen in Preenchimentos:
                Achou = False
                for Dt in Dados:
                    if(Dt["Nome"]==preen.Nome and Dt["Grupo"]==preen.Grupo and Dt["Selecao"]==preen.Selecao):
                        Achou = True
                        if (preen.ValorVerificacao != 'Ⱥ' and preen.ValorVerificacao != None):
                            Dt["QuantidadeTotalTodos"] +=1
                        if(preen.ValorVerificacao == 'Х'):
                            Dt["QuantidadeErrosTodos"] += 1
                        break
                if (Achou == False):
                    if (preen.ValorVerificacao == 'Х'):
                        Dados.append({"Nome": preen.Nome, "Grupo": preen.Grupo, "Selecao": preen.Selecao,
                                      "QuantidadeErrosUser": 0, "QuantidadeTotalUser": 0, "QuantidadeTotalTodos": 1,
                                      "QuantidadeErrosTodos": 1})
                    elif (preen.ValorVerificacao != 'Ⱥ' and preen.ValorVerificacao != None):
                        Dados.append({"Nome": preen.Nome, "Grupo": preen.Grupo, "Selecao": preen.Selecao,
                                      "QuantidadeErrosUser": 0, "QuantidadeTotalUser": 0, "QuantidadeTotalTodos": 1,
                                      "QuantidadeErrosTodos": 0})
                    else:
                        Dados.append({"Nome": preen.Nome, "Grupo": preen.Grupo, "Selecao": preen.Selecao,
                                      "QuantidadeErrosUser": 0, "QuantidadeTotalUser": 0, "QuantidadeTotalTodos": 0,
                                      "QuantidadeErrosTodos": 0})

        return Dados
