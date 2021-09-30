# Crie aqui as funções úteis aos vários aplicativos
from .models import (ConceitoEstudo, StatusConceitoEstudo, OrdemServico, StatusCalculo, Calculo, Modelo,
                     Verificacao, StatusModelo, Documento, StatusVerificacao, StatusDocumento, Integracao, Usuario,
                     StatusEmissao)

from datetime import datetime, date
from .models import Atividade, StatusAtividade, Disciplina, TipoDocumentoAtividade, FinalidadeAtividade


def update_atividades(info_data: dict, ID):
    """
    Função para atualizar as atividades
    :param info_data: dict():  informações vindas da tela de edição de atividades
    :param ID: int(): ID da atividade
    :return: bool() , str(): Status da inserção e  Retorna a mensagem da inserção
    """
    try:
        obj_atv = Atividade.objects.get(id=ID)
    except:
        return False, "Não foi possível encontrar a Atividade"
    # problema na  Os, Atividade não tem um objeto de OS
    stt_atividade = StatusAtividade.objects.get(id=info_data['Status'])
    obj_OS = OrdemServico.objects.get(id=info_data['OS'])
    obj_atv.Disciplina = Disciplina.objects.get(id=info_data['Disciplina'])
    obj_atv.Status = stt_atividade
    obj_atv.QtdDesenhos = info_data['QtdDesenhos']
    obj_atv.Tag = info_data['Tag']
    obj_atv.ComentarioCliente = (info_data['ComentarioCliente'] and True)
    obj_atv.StatusPDMSEngVolumetrica = info_data['StatusPDMSEngVolumetrica']
    obj_atv.AreaCorrespondente = info_data['AreaCorrespondente']
    obj_atv.Descricao = info_data['Descricao']
    obj_atv.TipoDocumento = TipoDocumentoAtividade.objects.get(id=info_data['TipoDocumento'])
    obj_atv.Finalidade = FinalidadeAtividade.objects.get(id=info_data['Finalidade'])
    RespEmiss, DataEmiss = user_and_data(info_data['RespEmissao'], info_data['DataEmissao'])
    obj_atv.DataPrazoEmissao = DataEmiss
    obj_atv.ResponsavelEmissao = RespEmiss

    if stt_atividade.Status == 'Projeto Emitido' and obj_atv.StatusEmissao.NomeStatus != 'Emitido':
        obj_atv.StatusEmissao = StatusEmissao.objects.get(NomeStatus='Emitido')
        obj_atv.DataEmitido = datetime.now()
    try:
        obj_atv.save()
    except:
        return False, 'Houve um problema para savar as informações'

    RespCalc, DataCalc = user_and_data(info_data['RespCalculo'], info_data['DataCalculo'])
    RespEstudo, DataEstudo = user_and_data(info_data['RespEstudo'], info_data['DataEstudo'])
    RespIntegr, DataIntegr = user_and_data(info_data['RespIntegracao'], info_data['DataIntegracao'])
    RespModel, DataModel = user_and_data(info_data['RespModelo'], info_data['DataModelo'])
    RespVerif, DataVerif = user_and_data(info_data['Respverificacao'], info_data['DataVerificacao'])
    RespDoc, DataDoc = user_and_data(info_data['RespDoc'], info_data['DataDoc'])

    CriarEstudo(obj_atv, DataEstudo, RespEstudo, obj_OS)
    CriarCalculo(obj_atv, DataCalc, RespCalc, obj_OS)
    CriarModeloEVerificacao(obj_atv, DataModel, DataVerif, RespModel, RespVerif, obj_OS)
    CriarDocumentoEVerificacao(obj_atv, DataDoc, DataVerif, RespDoc, RespVerif, obj_OS)
    CriarIntegracao(obj_atv, DataIntegr, RespIntegr, obj_OS)

    return True, 'Inserção bem sucedida'


def user_and_data(user_id, Data):
    """
    Função para converter a data e o usuário para um formato adequado
    :param user_id: int() id do usuário na tabela da civil
    :param Data: str() data
    :return: tuple() retorna (loginA1, datetime)
    """

    try:
        data_datetime = datetime.strptime(Data, '%Y-%m-%d')
    except:
        data_datetime = None

    if user_id:
        Login = Usuario.objects.get(id=user_id).UsuarioLoginA1
    else:
        Login = None

    return Login, data_datetime


def CriarEstudo(Ativd: Atividade, DataEstudo, RespEstudo, OS):
    """
    Cria Atividade de estudo ou exclui existente
    :param Ativd: obj() Objeto de Atividade
    :param DataEstudo: obj() datetime
    :param RespEstudo:str() login A1 (nome.sobrenome)
    :param OS: obj() Instancia de OS
    :return: Sem retorno
    """
    Estudos = ConceitoEstudo.objects.filter(Atividade=Ativd)

    if DataEstudo:

        if len(Estudos) == 0:
            EstudoNIniciado = StatusConceitoEstudo.objects.filter(Progresso=0)[0]
            ConceitoEst = ConceitoEstudo()
            ConceitoEst.Status = EstudoNIniciado
            ConceitoEst.Atividade = Ativd
            ConceitoEst.DataNaoIniciado = date.today()
            ConceitoEst.DataPlanejamentoInterno = DataEstudo
            ConceitoEst.OS = OrdemServico.objects.get(OS=OS)
            if RespEstudo:
                ConceitoEst.Responsavel = RespEstudo
                ConceitoEst.ResponsavelNaoIniciado = RespEstudo
            ConceitoEst.save()
        else:
            for Est in Estudos:
                Est.DataPlanejamentoInterno = DataEstudo
                if RespEstudo:
                    Est.Responsavel = RespEstudo
                Est.save()
    else:
        if len(Estudos) > 0:
            ConceitoEstudo.objects.filter(Atividade=Ativd).delete()


def CriarCalculo(Ativd, DataCalculo, RespCalculo, OS):
    """
    Cria Atividade de calculo ou exclui existente
    :param Ativd: obj() Objeto de Atividade
    :param DataCalculo: obj() datetime
    :param RespCalculo: str() login A1 (nome.sobrenome)
    :param OS: obj() Instancia de OS
    :return: Sem retorno
    """
    Calculos = Calculo.objects.filter(Atividade=Ativd)
    if DataCalculo:
        if len(Calculos) == 0:
            CalculoNIniciado = StatusCalculo.objects.filter(Progresso=0)[0]
            Calc = Calculo()
            Calc.Status = CalculoNIniciado
            Calc.Atividade = Ativd
            Calc.DataPlanejamentoInterno = DataCalculo
            Calc.OS = OS
            Calc.DataNaoIniciado = date.today()
            if RespCalculo:
                Calc.Responsavel = RespCalculo
                Calc.ResponsavelNaoIniciado = RespCalculo
            Calc.save()
        else:
            for Etp in Calculos:
                Etp.DataPlanejamentoInterno = DataCalculo
                if RespCalculo:
                    Etp.Responsavel = RespCalculo
                Etp.save()
    else:
        if len(Calculos) > 0:
            Calculo.objects.filter(Atividade=Ativd).delete()


def CriarModeloEVerificacao(Ativd, DataModelagem, DataVerif, RespModel, RespVerif, OS):
    """
    Cria Atividade de Modelo e Verificação ou exclui existente
    :param Ativd: obj() Objeto de Atividade
    :param DataModelagem: obj() datetime
    :param DataVerif: obj() datetime
    :param RespModel: str() login A1 (nome.sobrenome)
    :param RespVerif: str() login A1 (nome.sobrenome)
    :param OS: obj() Instancia de OS
    :return: Sem retorno
    """
    Modelos = Modelo.objects.filter(Atividade=Ativd)
    Verificacoes = Verificacao.objects.filter(Atividade=Ativd)
    if DataModelagem:
        if len(Modelos) == 0:
            ModNIniciado = StatusModelo.objects.filter(Progresso=0)[0]
            Mod = Modelo()
            Mod.Status = ModNIniciado
            Mod.Atividade = Ativd
            Mod.DataPlanejamentoInterno = DataModelagem
            Mod.OS = OS
            Mod.DataNaoIniciado = date.today()
            if RespModel:
                Mod.Responsavel = RespModel
                Mod.ResponsavelNaoIniciado = RespModel

            Mod.save()
            Verificacac = Verificacao()
            VerifNIniciado = StatusVerificacao.objects.filter(Progresso=0)[0]
            Verificacac.Status = VerifNIniciado
            Verificacac.Modelo = Mod
            Verificacac.DataNaoIniciado = date.today()
            if RespVerif:
                Verificacac.Responsavel = RespVerif
                Verificacac.ResponsavelNaoIniciado = RespVerif
            if DataVerif:
                Verificacac.DataPlanejamentoInterno = DataVerif
            else:
                Verificacac.DataPlanejamentoInterno = DataModelagem
            Verificacac.OS = OS
            Verificacac.Atividade = Ativd
            Verificacac.save()
        else:
            for Etp in Modelos:
                Etp.DataPlanejamentoInterno = DataModelagem
                if RespModel:
                    Etp.Responsavel = RespModel
                Etp.save()
                for EtpVer in Verificacoes:
                    if (EtpVer.Modelo):
                        if DataVerif:
                            EtpVer.DataPlanejamentoInterno = DataVerif
                        else:
                            EtpVer.DataPlanejamentoInterno = DataModelagem
                        if RespVerif:
                            EtpVer.Responsavel = RespVerif
                        EtpVer.save()
    else:
        if len(Verificacoes) > 0:
            Verificacao.objects.filter(Atividade=Ativd, Modelo__isnull=False).delete()
        if len(Modelos) > 0:
            Modelo.objects.filter(Atividade=Ativd).delete()


def CriarDocumentoEVerificacao(Ativd, DataDocumento, DataVerif, RespDocum, RespVerif, OS):
    """
    Cria Atividade de Documento e Verificação ou exclui existente
    :param Ativd: obj() Objeto de Atividade
    :param DataDocumento: obj() datetime
    :param DataVerif: obj() datetime
    :param RespDocum: str() login A1 (nome.sobrenome)
    :param RespVerif: str() login A1 (nome.sobrenome)
    :param OS: obj() Instancia de OS
    :return: Sem retorno
    """
    Documentos = Documento.objects.filter(Atividade=Ativd)
    Verificacoes = Verificacao.objects.filter(Atividade=Ativd)
    if DataDocumento:
        if len(Documentos) == 0:
            DocNIniciado = StatusDocumento.objects.filter(Progresso=0)[0]
            Doc = Documento()
            Doc.Status = DocNIniciado
            Doc.Atividade = Ativd
            Doc.DataPlanejamentoInterno = DataDocumento
            Doc.OS = OS
            Doc.DataNaoIniciado = date.today()
            if RespDocum:
                Doc.Responsavel = RespDocum
                Doc.ResponsavelNaoIniciado = RespDocum
            Doc.save()

            Verificacac = Verificacao()
            VerifNIniciado = StatusVerificacao.objects.filter(Progresso=0)[0]
            Verificacac.Status = VerifNIniciado
            Verificacac.Documento = Doc
            Verificacac.DataNaoIniciado = date.today()
            if RespVerif:
                Verificacac.Responsavel = RespVerif
                Verificacac.ResponsavelNaoIniciado = RespVerif
            if DataVerif:
                Verificacac.DataPlanejamentoInterno = DataVerif
            else:
                Verificacac.DataPlanejamentoInterno = DataDocumento
            Verificacac.OS = OS
            Verificacac.Atividade = Ativd
            Verificacac.save()
        else:
            for Etp in Documentos:
                Etp.DataPlanejamentoInterno = DataDocumento
                if RespDocum:
                    Etp.Responsavel = RespDocum
                Etp.save()
                for EtpVer in Verificacoes:
                    if (EtpVer.Documento):
                        if DataVerif:
                            EtpVer.DataPlanejamentoInterno = DataVerif
                        else:
                            EtpVer.DataPlanejamentoInterno = DataDocumento
                        if RespVerif:
                            EtpVer.Responsavel = RespVerif
                        EtpVer.save()
    else:
        if (len(Verificacoes) > 0):
            Verificacao.objects.filter(Atividade=Ativd, Documento__isnull=False).delete()
        if (len(Documentos) > 0):
            Documento.objects.filter(Atividade=Ativd).delete()


def CriarIntegracao(Ativd, DataIntegracao, RespIntegracao, OS):
    """
    Cria Atividade de Documento e Verificação ou exclui existente
    :param Ativd: obj() Objeto de Atividade
    :param DataIntegracao: obj() datetime
    :param RespIntegracao: str() login A1 (nome.sobrenome)
    :param OS: obj() Instancia de OS
    :return: Sem retorno
    """
    Integracoes = Integracao.objects.filter(Atividade=Ativd)
    if DataIntegracao:
        if len(Integracoes) == 0:
            Inte = Integracao()
            Inte.Atividade = Ativd
            Inte.DataPrazoIntegracao = DataIntegracao
            Inte.OS = OS
            Inte.DataCadastro = date.today()
            if RespIntegracao:
                Inte.Responsavel = RespIntegracao
            Inte.save()
        else:
            for Etp in Integracoes:
                Etp.DataPrazoIntegracao = DataIntegracao
                if RespIntegracao:
                    Etp.Responsavel = RespIntegracao
                Etp.save()
    else:
        if len(Integracoes) > 0:
            Integracao.objects.filter(Atividade=Ativd).delete()
<<<<<<< HEAD


=======
>>>>>>> devel
