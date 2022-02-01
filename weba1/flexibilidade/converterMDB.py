import os
import pyodbc
from celery_progress.backend import ProgressRecorder
from datetime import datetime
from django.conf import settings
from django.core import serializers
from .models import (Infoimports, Contents, Cversion, IbelData, InputAllowables, InputBends, InputControl, InputDisplmnt,
                     InputEquipment, InputExpjt, InputFlanges, InputForcmnt, InputHangers, InputNodalCoordinates,
                     InputNozzlesApi650, InputNozzlesCustom, InputNozzlesPd5500, InputNozzlesWrc297, InputOffsets,
                     InputReducers, InputRestraints, InputRigids, InputSiftees, InputTitle, InputUniform, InputUnits,
                     InputUserNodalCoordinates, InputWind, OutputComponentStresses, OutputDisplacements,
                     OutputDnvComponent, OutputEquipment, OutputGlobalElementForces, OutputHangers,
                     OutputLocalElementForces,OutputRestraints, OutputRestraintsSummary, OutputStress,
                     RestraintExcludeTableUser, RestraintTypes, SifOrTeeType, TbItensTabelaRelatorio,InfoimportsAgenda, TbSystemFlex, FilesReportFlex, TbAtividadesFlexArquivos,
                     TbAtividadesFlex)
from celery import Celery, Task, shared_task
import celery

# comando para executar o celery: celery -A weba1 worker -l info -P threads

@celery.task(bind=True,)
def Limpar_E_Converter_Report3D(self, idArquivo, idSistema):
    #print("Limpando BD")
    Arquivo = FilesReportFlex.objects.get(tb_frf_id=idArquivo)
    progress_recorder = ProgressRecorder(self)
    Sistema = TbSystemFlex.objects.get(tb_sf_id=idSistema)
    etapas = 38;
    if(Sistema.tb_sf_id_inim):
        Rep3DApagar = Infoimports.objects.filter(id=Sistema.tb_sf_id_inim.id).first()
        Sistema.tb_sf_id_inim = None;
        Sistema.save()
        progress_recorder.set_progress(1, etapas, "Excluindo Modelo Atual...")
        if(Rep3DApagar):
            IbelData.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputAllowables.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputBends.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputControl.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputDisplmnt.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputEquipment.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputExpjt.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputFlanges.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputForcmnt.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputHangers.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNodalCoordinates.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNozzlesApi650.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNozzlesCustom.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNozzlesPd5500.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNozzlesWrc297.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputOffsets.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputReducers.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputRestraints.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputRigids.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputSiftees.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputTitle.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputUniform.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputUnits.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputUserNodalCoordinates.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputWind.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputComponentStresses.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputDisplacements.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputDnvComponent.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputEquipment.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputGlobalElementForces.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputHangers.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputLocalElementForces.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputRestraints.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputRestraintsSummary.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputStress.objects.filter(ddsid=Rep3DApagar.id).delete()
            RestraintExcludeTableUser.objects.filter(ddsid=Rep3DApagar.id).delete()
            RestraintTypes.objects.filter(ddsid=Rep3DApagar.id).delete()
            SifOrTeeType.objects.filter(ddsid=Rep3DApagar.id).delete()
            TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=Rep3DApagar.id).delete()
            InfoimportsAgenda.objects.filter(InfoImportsAgenda_id_inim=Rep3DApagar.id).delete()
            Infoimports.objects.filter(id=Rep3DApagar.id).delete()

    InfoImpsRemover = Infoimports.objects.filter(os=str(Sistema.tb_sf_id_so.tb_so_type) + str(Sistema.tb_sf_id_so.tb_so_num), sistema=Sistema.tb_sf_name, revisão="R"+str(Sistema.tb_sf_rev))
    for sis in InfoImpsRemover:
        SistemasInfoImp = TbSystemFlex.objects.filter(tb_sf_id_inim=sis.id) 
        for sistap in SistemasInfoImp:
            sistap.tb_sf_id_inim = None
            sistap.save()
        IbelData.objects.filter(ddsid=sis.id).delete()
        InputAllowables.objects.filter(ddsid=sis.id).delete()
        InputBends.objects.filter(ddsid=sis.id).delete()
        InputControl.objects.filter(ddsid=sis.id).delete()
        InputDisplmnt.objects.filter(ddsid=sis.id).delete()
        InputEquipment.objects.filter(ddsid=sis.id).delete()
        InputExpjt.objects.filter(ddsid=sis.id).delete()
        InputFlanges.objects.filter(ddsid=sis.id).delete()
        InputForcmnt.objects.filter(ddsid=sis.id).delete()
        InputHangers.objects.filter(ddsid=sis.id).delete()
        InputNodalCoordinates.objects.filter(ddsid=sis.id).delete()
        InputNozzlesApi650.objects.filter(ddsid=sis.id).delete()
        InputNozzlesCustom.objects.filter(ddsid=sis.id).delete()
        InputNozzlesPd5500.objects.filter(ddsid=sis.id).delete()
        InputNozzlesWrc297.objects.filter(ddsid=sis.id).delete()
        InputOffsets.objects.filter(ddsid=sis.id).delete()
        InputReducers.objects.filter(ddsid=sis.id).delete()
        InputRestraints.objects.filter(ddsid=sis.id).delete()
        InputRigids.objects.filter(ddsid=sis.id).delete()
        InputSiftees.objects.filter(ddsid=sis.id).delete()
        InputTitle.objects.filter(ddsid=sis.id).delete()
        InputUniform.objects.filter(ddsid=sis.id).delete()
        InputUnits.objects.filter(ddsid=sis.id).delete()
        InputUserNodalCoordinates.objects.filter(ddsid=sis.id).delete()
        InputWind.objects.filter(ddsid=sis.id).delete()
        OutputComponentStresses.objects.filter(ddsid=sis.id).delete()
        OutputDisplacements.objects.filter(ddsid=sis.id).delete()
        OutputDnvComponent.objects.filter(ddsid=sis.id).delete()
        OutputEquipment.objects.filter(ddsid=sis.id).delete()
        OutputGlobalElementForces.objects.filter(ddsid=sis.id).delete()
        OutputHangers.objects.filter(ddsid=sis.id).delete()
        OutputLocalElementForces.objects.filter(ddsid=sis.id).delete()
        OutputRestraints.objects.filter(ddsid=sis.id).delete()
        OutputRestraintsSummary.objects.filter(ddsid=sis.id).delete()
        OutputStress.objects.filter(ddsid=sis.id).delete()
        RestraintExcludeTableUser.objects.filter(ddsid=sis.id).delete()
        RestraintTypes.objects.filter(ddsid=sis.id).delete()
        SifOrTeeType.objects.filter(ddsid=sis.id).delete()
        TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=sis.id).delete()
        InfoimportsAgenda.objects.filter(InfoImportsAgenda_id_inim=sis.id).delete()
        Infoimports.objects.filter(id=sis.id).delete()

    InfoImpsRemover = Infoimports.objects.filter(os=str(Sistema.tb_sf_id_so.tb_so_num), sistema=Sistema.tb_sf_name, revisão="R"+str(Sistema.tb_sf_rev))
    for sis in InfoImpsRemover:
        SistemasInfoImp = TbSystemFlex.objects.filter(tb_sf_id_inim=sis.id) 
        for sistap in SistemasInfoImp:
            sistap.tb_sf_id_inim = None
            sistap.save()
        IbelData.objects.filter(ddsid=sis.id).delete()
        InputAllowables.objects.filter(ddsid=sis.id).delete()
        InputBends.objects.filter(ddsid=sis.id).delete()
        InputControl.objects.filter(ddsid=sis.id).delete()
        InputDisplmnt.objects.filter(ddsid=sis.id).delete()
        InputEquipment.objects.filter(ddsid=sis.id).delete()
        InputExpjt.objects.filter(ddsid=sis.id).delete()
        InputFlanges.objects.filter(ddsid=sis.id).delete()
        InputForcmnt.objects.filter(ddsid=sis.id).delete()
        InputHangers.objects.filter(ddsid=sis.id).delete()
        InputNodalCoordinates.objects.filter(ddsid=sis.id).delete()
        InputNozzlesApi650.objects.filter(ddsid=sis.id).delete()
        InputNozzlesCustom.objects.filter(ddsid=sis.id).delete()
        InputNozzlesPd5500.objects.filter(ddsid=sis.id).delete()
        InputNozzlesWrc297.objects.filter(ddsid=sis.id).delete()
        InputOffsets.objects.filter(ddsid=sis.id).delete()
        InputReducers.objects.filter(ddsid=sis.id).delete()
        InputRestraints.objects.filter(ddsid=sis.id).delete()
        InputRigids.objects.filter(ddsid=sis.id).delete()
        InputSiftees.objects.filter(ddsid=sis.id).delete()
        InputTitle.objects.filter(ddsid=sis.id).delete()
        InputUniform.objects.filter(ddsid=sis.id).delete()
        InputUnits.objects.filter(ddsid=sis.id).delete()
        InputUserNodalCoordinates.objects.filter(ddsid=sis.id).delete()
        InputWind.objects.filter(ddsid=sis.id).delete()
        OutputComponentStresses.objects.filter(ddsid=sis.id).delete()
        OutputDisplacements.objects.filter(ddsid=sis.id).delete()
        OutputDnvComponent.objects.filter(ddsid=sis.id).delete()
        OutputEquipment.objects.filter(ddsid=sis.id).delete()
        OutputGlobalElementForces.objects.filter(ddsid=sis.id).delete()
        OutputHangers.objects.filter(ddsid=sis.id).delete()
        OutputLocalElementForces.objects.filter(ddsid=sis.id).delete()
        OutputRestraints.objects.filter(ddsid=sis.id).delete()
        OutputRestraintsSummary.objects.filter(ddsid=sis.id).delete()
        OutputStress.objects.filter(ddsid=sis.id).delete()
        RestraintExcludeTableUser.objects.filter(ddsid=sis.id).delete()
        RestraintTypes.objects.filter(ddsid=sis.id).delete()
        SifOrTeeType.objects.filter(ddsid=sis.id).delete()
        Infoimports.objects.filter(id=sis.id).delete()
    #print("Convertendo arquivo")
    Caminho = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/" + str(Arquivo.tb_frf_file)
    progress_recorder.set_progress(2, etapas, "Lendo Arquivo...")
    conn = pyodbc.connect("Driver={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + str(Caminho) + ';')

    cursor = conn.cursor()

    progress_recorder.set_progress(3, etapas, "Criando novo info de modelo...")
    InfoModelo = Criar_Info_Modelo(str(Sistema.tb_sf_id_so.tb_so_type) + str(Sistema.tb_sf_id_so.tb_so_num), Sistema.tb_sf_name, "R" + str(Sistema.tb_sf_rev))
    InfoModelo.save()

    #print("OS: " + InfoModelo.os + " Sistema: " + InfoModelo.sistema + " Revisão: " + InfoModelo.revisão + " Data: " + InfoModelo.dataenvio)

    progress_recorder.set_progress(4, etapas, "Importando Input Units...")
    Importar_Units(InfoModelo, cursor)

    progress_recorder.set_progress(5, etapas, "Importando Input Basic Element Data...")
    Importar_IBEL_DATA(InfoModelo, cursor)

    progress_recorder.set_progress(6, etapas, "Importando Contents...")
    #Importar_Contents(InfoModelo, cursor)

    progress_recorder.set_progress(7, etapas, "Importando CVersion...")
    #Importar_CVersion(InfoModelo, cursor)

    progress_recorder.set_progress(8, etapas, "Importando Output Stresses...")
    Importar_Output_Stress(InfoModelo, cursor)

    progress_recorder.set_progress(9, etapas, "Importando Restraint Summary...")
    Importar_Output_Restraints_Summary(InfoModelo, cursor)

    progress_recorder.set_progress(10, etapas, "Importando Output Restraints...")
    Importar_Output_Restraints(InfoModelo, cursor)

    progress_recorder.set_progress(11, etapas, "Importando Output Hangers...")
    Importar_Output_Hangers(InfoModelo, cursor)

    progress_recorder.set_progress(12, etapas, "Importando Sif Tee Types...")
    Importar_Sif_Tee_Types(InfoModelo, cursor)

    progress_recorder.set_progress(13, etapas, "Importando Global Element Forces...")
    Import_Global_Element_Forces(InfoModelo, cursor)

    progress_recorder.set_progress(14, etapas, "Importando Output Displacements...")
    Importar_Output_Displacements(InfoModelo, cursor)

    progress_recorder.set_progress(15, etapas, "Importando Input Wind...")
    Importar_Input_Wind(InfoModelo, cursor)

    progress_recorder.set_progress(16, etapas, "Importando Input User Nodal Coordinates...")
    Importar_Input_User_Nodal_Coordinates(InfoModelo, cursor)


    progress_recorder.set_progress(17, etapas, "Importando Input Uniform...")
    Importar_Input_Uniform(InfoModelo, cursor)


    progress_recorder.set_progress(18, etapas, "Importando Input Title...")
    Importar_Input_Title(InfoModelo, cursor)


    progress_recorder.set_progress(19, etapas, "Importando Sif e Tees...")
    Importar_Input_SifTees(InfoModelo, cursor)

    progress_recorder.set_progress(20, etapas, "Importando Input Rigids...")
    Importar_Input_Rigids(InfoModelo, cursor)

    progress_recorder.set_progress(21, etapas, "Importando Input Restraints...")
    Importar_Input_Restraints(InfoModelo, cursor)

    progress_recorder.set_progress(22, etapas, "Importando Input Reducers...")
    Importar_Input_Reducers(InfoModelo, cursor)

    progress_recorder.set_progress(23, etapas, "Importando Input Offsets...")
    Importar_Input_Offsets(InfoModelo, cursor)

    progress_recorder.set_progress(24, etapas, "Importando Nozzle PD5500...")
    Importar_Input_Nozzles_PD5500(InfoModelo, cursor)

    progress_recorder.set_progress(25, etapas, "Importando Nozzle WRC297...")
    Importar_Input_Nozzles_WRC297(InfoModelo, cursor)

    progress_recorder.set_progress(26, etapas, "Importando Nozzle Custom...")
    Importar_Input_Nozzles_Custom(InfoModelo, cursor)

    progress_recorder.set_progress(27, etapas, "Importando Nozzle API650...")
    Importar_Input_Nozzles_API650(InfoModelo, cursor)

    progress_recorder.set_progress(28, etapas, "Importando Nodal Coordinates...")
    Importar_Input_Nodal_Coordinates(InfoModelo, cursor)

    progress_recorder.set_progress(29, etapas, "Importando Input Hangers...")
    Importar_Input_Hangers(InfoModelo, cursor)

    progress_recorder.set_progress(30, etapas, "Importando Input Flanges...")
    Importar_Input_Flanges(InfoModelo, cursor)

    progress_recorder.set_progress(31, etapas, "Importando Forc Mnt...")
    Importar_Input_Forc_Mnt(InfoModelo, cursor)

    progress_recorder.set_progress(32, etapas, "Importando Expansion Joint...")
    Importar_Input_ExpJ(InfoModelo, cursor)

    progress_recorder.set_progress(33, etapas, "Importando Equipment...")
    Importar_Input_Equipment(InfoModelo, cursor)

    progress_recorder.set_progress(34, etapas, "Importando Input Displacement...")
    Importar_Input_Displacement(InfoModelo, cursor)

    progress_recorder.set_progress(35, etapas, "Importando Input Control...")
    Importar_Input_Control(InfoModelo, cursor)

    progress_recorder.set_progress(36, etapas, "Importando Bends...")
    Importar_Input_Bends(InfoModelo, cursor)

    progress_recorder.set_progress(37, etapas, "Importando Restraint Types...")
    Importar_RestraintTypes(InfoModelo, cursor)

    conn.close()

    Arquivo.tb_frf_file.delete()
    Arquivo.delete()
    Sistema.tb_sf_id_inim=InfoModelo
    Sistema.save()

    ##APAGAR ARQUIVO
    progress_recorder.set_progress(etapas, etapas, "Apagando arquivo base e finalizando...")
    
    return ' '


@celery.task(bind=True,)
def Limpar_E_Converter_Report3DAtividade(self, idArquivo, IDAtividade):
    #print("Limpando BD")
    Arquivo = TbAtividadesFlexArquivos.objects.get(tb_atvflex_arq_id=idArquivo)
    progress_recorder = ProgressRecorder(self)
    Atividade = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
    etapas = 38;
    if(Atividade.tb_atvflex_id_inim):
        Rep3DApagar = Infoimports.objects.filter(id=Atividade.tb_atvflex_id_inim.id).first()
        Atividade.tb_atvflex_id_inim = None;
        Atividade.save()
        progress_recorder.set_progress(1, etapas, "Excluindo Modelo Atual...")
        if(Rep3DApagar):
            IbelData.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputAllowables.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputBends.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputControl.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputDisplmnt.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputEquipment.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputExpjt.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputFlanges.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputForcmnt.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputHangers.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNodalCoordinates.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNozzlesApi650.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNozzlesCustom.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNozzlesPd5500.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputNozzlesWrc297.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputOffsets.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputReducers.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputRestraints.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputRigids.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputSiftees.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputTitle.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputUniform.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputUnits.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputUserNodalCoordinates.objects.filter(ddsid=Rep3DApagar.id).delete()
            InputWind.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputComponentStresses.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputDisplacements.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputDnvComponent.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputEquipment.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputGlobalElementForces.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputHangers.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputLocalElementForces.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputRestraints.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputRestraintsSummary.objects.filter(ddsid=Rep3DApagar.id).delete()
            OutputStress.objects.filter(ddsid=Rep3DApagar.id).delete()
            RestraintExcludeTableUser.objects.filter(ddsid=Rep3DApagar.id).delete()
            RestraintTypes.objects.filter(ddsid=Rep3DApagar.id).delete()
            SifOrTeeType.objects.filter(ddsid=Rep3DApagar.id).delete()
            TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=Rep3DApagar.id).delete()
            InfoimportsAgenda.objects.filter(InfoImportsAgenda_id_inim=Rep3DApagar.id).delete()
            Infoimports.objects.filter(id=Rep3DApagar.id).delete()

    InfoImpsRemover = Infoimports.objects.filter(os=str(Atividade.tb_atvflex_os.tb_so_type) + str(Atividade.tb_atvflex_os.tb_so_num), sistema=Atividade.tb_atvflex_identificador.tb_atv_ident_identif + '{0}'.format(str(Atividade.tb_atvflex_serialnumber).zfill(3)), revisão="R"+str(Atividade.tb_atvflex_revisao))
    for sis in InfoImpsRemover:
        SistemasInfoImp2 = TbAtividadesFlex.objects.filter(tb_atvflex_id_inim=sis.id) 
        for sistap in SistemasInfoImp2:
            sistap.tb_atvflex_id_inim = None
            sistap.save()
        IbelData.objects.filter(ddsid=sis.id).delete()
        InputAllowables.objects.filter(ddsid=sis.id).delete()
        InputBends.objects.filter(ddsid=sis.id).delete()
        InputControl.objects.filter(ddsid=sis.id).delete()
        InputDisplmnt.objects.filter(ddsid=sis.id).delete()
        InputEquipment.objects.filter(ddsid=sis.id).delete()
        InputExpjt.objects.filter(ddsid=sis.id).delete()
        InputFlanges.objects.filter(ddsid=sis.id).delete()
        InputForcmnt.objects.filter(ddsid=sis.id).delete()
        InputHangers.objects.filter(ddsid=sis.id).delete()
        InputNodalCoordinates.objects.filter(ddsid=sis.id).delete()
        InputNozzlesApi650.objects.filter(ddsid=sis.id).delete()
        InputNozzlesCustom.objects.filter(ddsid=sis.id).delete()
        InputNozzlesPd5500.objects.filter(ddsid=sis.id).delete()
        InputNozzlesWrc297.objects.filter(ddsid=sis.id).delete()
        InputOffsets.objects.filter(ddsid=sis.id).delete()
        InputReducers.objects.filter(ddsid=sis.id).delete()
        InputRestraints.objects.filter(ddsid=sis.id).delete()
        InputRigids.objects.filter(ddsid=sis.id).delete()
        InputSiftees.objects.filter(ddsid=sis.id).delete()
        InputTitle.objects.filter(ddsid=sis.id).delete()
        InputUniform.objects.filter(ddsid=sis.id).delete()
        InputUnits.objects.filter(ddsid=sis.id).delete()
        InputUserNodalCoordinates.objects.filter(ddsid=sis.id).delete()
        InputWind.objects.filter(ddsid=sis.id).delete()
        OutputComponentStresses.objects.filter(ddsid=sis.id).delete()
        OutputDisplacements.objects.filter(ddsid=sis.id).delete()
        OutputDnvComponent.objects.filter(ddsid=sis.id).delete()
        OutputEquipment.objects.filter(ddsid=sis.id).delete()
        OutputGlobalElementForces.objects.filter(ddsid=sis.id).delete()
        OutputHangers.objects.filter(ddsid=sis.id).delete()
        OutputLocalElementForces.objects.filter(ddsid=sis.id).delete()
        OutputRestraints.objects.filter(ddsid=sis.id).delete()
        OutputRestraintsSummary.objects.filter(ddsid=sis.id).delete()
        OutputStress.objects.filter(ddsid=sis.id).delete()
        RestraintExcludeTableUser.objects.filter(ddsid=sis.id).delete()
        RestraintTypes.objects.filter(ddsid=sis.id).delete()
        SifOrTeeType.objects.filter(ddsid=sis.id).delete()
        Infoimports.objects.filter(id=sis.id).delete()

    #print("Convertendo arquivo")
    Caminho = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/" + str(Arquivo.tb_atvflex_arq_arquivo)
    progress_recorder.set_progress(2, etapas, "Lendo Arquivo...")
    conn = pyodbc.connect("Driver={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + str(Caminho) + ';')

    cursor = conn.cursor()

    progress_recorder.set_progress(3, etapas, "Criando novo info de modelo...")
    InfoModelo = Criar_Info_Modelo(str(Atividade.tb_atvflex_os.tb_so_type) + str(Atividade.tb_atvflex_os.tb_so_num), Atividade.tb_atvflex_identificador.tb_atv_ident_identif + '{0}'.format(str(Atividade.tb_atvflex_serialnumber).zfill(3)), "R"+str(Atividade.tb_atvflex_revisao))
    InfoModelo.save()

    #print("OS: " + InfoModelo.os + " Sistema: " + InfoModelo.sistema + " Revisão: " + InfoModelo.revisão + " Data: " + InfoModelo.dataenvio)

    progress_recorder.set_progress(4, etapas, "Importando Input Units...")
    Importar_Units(InfoModelo, cursor)

    progress_recorder.set_progress(5, etapas, "Importando Input Basic Element Data...")
    Importar_IBEL_DATA(InfoModelo, cursor)

    progress_recorder.set_progress(6, etapas, "Importando Contents...")
    #Importar_Contents(InfoModelo, cursor)

    progress_recorder.set_progress(7, etapas, "Importando CVersion...")
    #Importar_CVersion(InfoModelo, cursor)

    progress_recorder.set_progress(8, etapas, "Importando Output Stresses...")
    Importar_Output_Stress(InfoModelo, cursor)

    progress_recorder.set_progress(9, etapas, "Importando Restraint Summary...")
    Importar_Output_Restraints_Summary(InfoModelo, cursor)

    progress_recorder.set_progress(10, etapas, "Importando Output Restraints...")
    Importar_Output_Restraints(InfoModelo, cursor)

    progress_recorder.set_progress(11, etapas, "Importando Output Hangers...")
    Importar_Output_Hangers(InfoModelo, cursor)

    progress_recorder.set_progress(12, etapas, "Importando Sif Tee Types...")
    Importar_Sif_Tee_Types(InfoModelo, cursor)

    progress_recorder.set_progress(13, etapas, "Importando Global Element Forces...")
    Import_Global_Element_Forces(InfoModelo, cursor)

    progress_recorder.set_progress(14, etapas, "Importando Output Displacements...")
    Importar_Output_Displacements(InfoModelo, cursor)

    progress_recorder.set_progress(15, etapas, "Importando Input Wind...")
    Importar_Input_Wind(InfoModelo, cursor)

    progress_recorder.set_progress(16, etapas, "Importando Input User Nodal Coordinates...")
    Importar_Input_User_Nodal_Coordinates(InfoModelo, cursor)


    progress_recorder.set_progress(17, etapas, "Importando Input Uniform...")
    Importar_Input_Uniform(InfoModelo, cursor)


    progress_recorder.set_progress(18, etapas, "Importando Input Title...")
    Importar_Input_Title(InfoModelo, cursor)


    progress_recorder.set_progress(19, etapas, "Importando Sif e Tees...")
    Importar_Input_SifTees(InfoModelo, cursor)

    progress_recorder.set_progress(20, etapas, "Importando Input Rigids...")
    Importar_Input_Rigids(InfoModelo, cursor)

    progress_recorder.set_progress(21, etapas, "Importando Input Restraints...")
    Importar_Input_Restraints(InfoModelo, cursor)

    progress_recorder.set_progress(22, etapas, "Importando Input Reducers...")
    Importar_Input_Reducers(InfoModelo, cursor)

    progress_recorder.set_progress(23, etapas, "Importando Input Offsets...")
    Importar_Input_Offsets(InfoModelo, cursor)

    progress_recorder.set_progress(24, etapas, "Importando Nozzle PD5500...")
    Importar_Input_Nozzles_PD5500(InfoModelo, cursor)

    progress_recorder.set_progress(25, etapas, "Importando Nozzle WRC297...")
    Importar_Input_Nozzles_WRC297(InfoModelo, cursor)

    progress_recorder.set_progress(26, etapas, "Importando Nozzle Custom...")
    Importar_Input_Nozzles_Custom(InfoModelo, cursor)

    progress_recorder.set_progress(27, etapas, "Importando Nozzle API650...")
    Importar_Input_Nozzles_API650(InfoModelo, cursor)

    progress_recorder.set_progress(28, etapas, "Importando Nodal Coordinates...")
    Importar_Input_Nodal_Coordinates(InfoModelo, cursor)

    progress_recorder.set_progress(29, etapas, "Importando Input Hangers...")
    Importar_Input_Hangers(InfoModelo, cursor)

    progress_recorder.set_progress(30, etapas, "Importando Input Flanges...")
    Importar_Input_Flanges(InfoModelo, cursor)

    progress_recorder.set_progress(31, etapas, "Importando Forc Mnt...")
    Importar_Input_Forc_Mnt(InfoModelo, cursor)

    progress_recorder.set_progress(32, etapas, "Importando Expansion Joint...")
    Importar_Input_ExpJ(InfoModelo, cursor)

    progress_recorder.set_progress(33, etapas, "Importando Equipment...")
    Importar_Input_Equipment(InfoModelo, cursor)

    progress_recorder.set_progress(34, etapas, "Importando Input Displacement...")
    Importar_Input_Displacement(InfoModelo, cursor)

    progress_recorder.set_progress(35, etapas, "Importando Input Control...")
    Importar_Input_Control(InfoModelo, cursor)

    progress_recorder.set_progress(36, etapas, "Importando Bends...")
    Importar_Input_Bends(InfoModelo, cursor)

    progress_recorder.set_progress(37, etapas, "Importando Restraint Types...")
    Importar_RestraintTypes(InfoModelo, cursor)

    conn.close()

    Arquivo.tb_atvflex_arq_arquivo.delete()
    Arquivo.delete()
    Atividade.tb_atvflex_id_inim=InfoModelo
    Atividade.save()

    ##APAGAR ARQUIVO
    progress_recorder.set_progress(etapas, etapas, "Apagando arquivo base e finalizando...")
    
    return ' '

def RemoverSistema_BD(OS, Sistema, Revisao):
    #print("Limpando BD")
    infoimps = Infoimports.objects.all().filter(os=OS).filter(
        sistema=Sistema).filter(revisão=Revisao)
    for inf in infoimps:
        IbelData.objects.filter(ddsid=inf.id).delete()
        InputAllowables.objects.filter(ddsid=inf.id).delete()
        InputBends.objects.filter(ddsid=inf.id).delete()
        InputControl.objects.filter(ddsid=inf.id).delete()
        InputDisplmnt.objects.filter(ddsid=inf.id).delete()
        InputEquipment.objects.filter(ddsid=inf.id).delete()
        InputExpjt.objects.filter(ddsid=inf.id).delete()
        InputFlanges.objects.filter(ddsid=inf.id).delete()
        InputForcmnt.objects.filter(ddsid=inf.id).delete()
        InputHangers.objects.filter(ddsid=inf.id).delete()
        InputNodalCoordinates.objects.filter(ddsid=inf.id).delete()
        InputNozzlesApi650.objects.filter(ddsid=inf.id).delete()
        InputNozzlesCustom.objects.filter(ddsid=inf.id).delete()
        InputNozzlesPd5500.objects.filter(ddsid=inf.id).delete()
        InputNozzlesWrc297.objects.filter(ddsid=inf.id).delete()
        InputOffsets.objects.filter(ddsid=inf.id).delete()
        InputReducers.objects.filter(ddsid=inf.id).delete()
        InputRestraints.objects.filter(ddsid=inf.id).delete()
        InputRigids.objects.filter(ddsid=inf.id).delete()
        InputSiftees.objects.filter(ddsid=inf.id).delete()
        InputTitle.objects.filter(ddsid=inf.id).delete()
        InputUniform.objects.filter(ddsid=inf.id).delete()
        InputUnits.objects.filter(ddsid=inf.id).delete()
        InputUserNodalCoordinates.objects.filter(ddsid=inf.id).delete()
        InputWind.objects.filter(ddsid=inf.id).delete()
        OutputComponentStresses.objects.filter(ddsid=inf.id).delete()
        OutputDisplacements.objects.filter(ddsid=inf.id).delete()
        OutputDnvComponent.objects.filter(ddsid=inf.id).delete()
        OutputEquipment.objects.filter(ddsid=inf.id).delete()
        OutputGlobalElementForces.objects.filter(ddsid=inf.id).delete()
        OutputHangers.objects.filter(ddsid=inf.id).delete()
        OutputLocalElementForces.objects.filter(ddsid=inf.id).delete()
        OutputRestraints.objects.filter(ddsid=inf.id).delete()
        OutputRestraintsSummary.objects.filter(ddsid=inf.id).delete()
        OutputStress.objects.filter(ddsid=inf.id).delete()
        RestraintExcludeTableUser.objects.filter(ddsid=inf.id).delete()
        RestraintTypes.objects.filter(ddsid=inf.id).delete()
        SifOrTeeType.objects.filter(ddsid=inf.id).delete()
        TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=inf.id).delete()
        InfoimportsAgenda.objects.filter(InfoImportsAgenda_id_inim=inf.id).delete()
        Infoimports.objects.filter(id=inf.id).delete()

@shared_task(bind=True)
def Limpar_E_Converter_BD(self, OS, Sistema, Revisao, Arquivo):
    #print("Limpando BD")
    progress_recorder = ProgressRecorder(self)
    infoimps = Infoimports.objects.all().filter(os=OS).filter(
        sistema=Sistema).filter(revisão=Revisao)

    etapas = 38;

    for inf in infoimps:
        progress_recorder.set_progress(1, etapas, "Excluindo Modelo Atual...")
        IbelData.objects.filter(ddsid=inf.id).delete()
        InputAllowables.objects.filter(ddsid=inf.id).delete()
        InputBends.objects.filter(ddsid=inf.id).delete()
        InputControl.objects.filter(ddsid=inf.id).delete()
        InputDisplmnt.objects.filter(ddsid=inf.id).delete()
        InputEquipment.objects.filter(ddsid=inf.id).delete()
        InputExpjt.objects.filter(ddsid=inf.id).delete()
        InputFlanges.objects.filter(ddsid=inf.id).delete()
        InputForcmnt.objects.filter(ddsid=inf.id).delete()
        InputHangers.objects.filter(ddsid=inf.id).delete()
        InputNodalCoordinates.objects.filter(ddsid=inf.id).delete()
        InputNozzlesApi650.objects.filter(ddsid=inf.id).delete()
        InputNozzlesCustom.objects.filter(ddsid=inf.id).delete()
        InputNozzlesPd5500.objects.filter(ddsid=inf.id).delete()
        InputNozzlesWrc297.objects.filter(ddsid=inf.id).delete()
        InputOffsets.objects.filter(ddsid=inf.id).delete()
        InputReducers.objects.filter(ddsid=inf.id).delete()
        InputRestraints.objects.filter(ddsid=inf.id).delete()
        InputRigids.objects.filter(ddsid=inf.id).delete()
        InputSiftees.objects.filter(ddsid=inf.id).delete()
        InputTitle.objects.filter(ddsid=inf.id).delete()
        InputUniform.objects.filter(ddsid=inf.id).delete()
        InputUnits.objects.filter(ddsid=inf.id).delete()
        InputUserNodalCoordinates.objects.filter(ddsid=inf.id).delete()
        InputWind.objects.filter(ddsid=inf.id).delete()
        OutputComponentStresses.objects.filter(ddsid=inf.id).delete()
        OutputDisplacements.objects.filter(ddsid=inf.id).delete()
        OutputDnvComponent.objects.filter(ddsid=inf.id).delete()
        OutputEquipment.objects.filter(ddsid=inf.id).delete()
        OutputGlobalElementForces.objects.filter(ddsid=inf.id).delete()
        OutputHangers.objects.filter(ddsid=inf.id).delete()
        OutputLocalElementForces.objects.filter(ddsid=inf.id).delete()
        OutputRestraints.objects.filter(ddsid=inf.id).delete()
        OutputRestraintsSummary.objects.filter(ddsid=inf.id).delete()
        OutputStress.objects.filter(ddsid=inf.id).delete()
        RestraintExcludeTableUser.objects.filter(ddsid=inf.id).delete()
        RestraintTypes.objects.filter(ddsid=inf.id).delete()
        SifOrTeeType.objects.filter(ddsid=inf.id).delete()
        TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=inf.id).delete()
        InfoimportsAgenda.objects.filter(InfoImportsAgenda_id_inim=inf.id).delete()
        Infoimports.objects.filter(id=inf.id).delete()

    #print("Convertendo arquivo")
    Caminho = os.path.join(settings.MEDIA_ROOT, "a1flx/" + Arquivo)
    progress_recorder.set_progress(2, etapas, "Lendo Arquivo...")
    conn = pyodbc.connect("Driver={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + str(Caminho) + ';')

    cursor = conn.cursor()

    progress_recorder.set_progress(3, etapas, "Criando novo info de modelo...")
    InfoModelo = Criar_Info_Modelo(OS, Sistema, Revisao)
    InfoModelo.save()

    #print("OS: " + InfoModelo.os + " Sistema: " + InfoModelo.sistema + " Revisão: " + InfoModelo.revisão + " Data: " + InfoModelo.dataenvio)

    progress_recorder.set_progress(4, etapas, "Importando Input Units...")
    Importar_Units(InfoModelo, cursor)

    progress_recorder.set_progress(5, etapas, "Importando Input Basic Element Data...")
    Importar_IBEL_DATA(InfoModelo, cursor)

    progress_recorder.set_progress(6, etapas, "Importando Contents...")
    #Importar_Contents(InfoModelo, cursor)

    progress_recorder.set_progress(7, etapas, "Importando CVersion...")
    #Importar_CVersion(InfoModelo, cursor)

    progress_recorder.set_progress(8, etapas, "Importando Output Stresses...")
    Importar_Output_Stress(InfoModelo, cursor)

    progress_recorder.set_progress(9, etapas, "Importando Restraint Summary...")
    Importar_Output_Restraints_Summary(InfoModelo, cursor)

    progress_recorder.set_progress(10, etapas, "Importando Output Restraints...")
    Importar_Output_Restraints(InfoModelo, cursor)

    progress_recorder.set_progress(11, etapas, "Importando Output Hangers...")
    Importar_Output_Hangers(InfoModelo, cursor)

    progress_recorder.set_progress(12, etapas, "Importando Sif Tee Types...")
    Importar_Sif_Tee_Types(InfoModelo, cursor)

    progress_recorder.set_progress(13, etapas, "Importando Global Element Forces...")
    Import_Global_Element_Forces(InfoModelo, cursor)

    progress_recorder.set_progress(14, etapas, "Importando Output Displacements...")
    Importar_Output_Displacements(InfoModelo, cursor)

    progress_recorder.set_progress(15, etapas, "Importando Input Wind...")
    Importar_Input_Wind(InfoModelo, cursor)

    progress_recorder.set_progress(16, etapas, "Importando Input User Nodal Coordinates...")
    Importar_Input_User_Nodal_Coordinates(InfoModelo, cursor)


    progress_recorder.set_progress(17, etapas, "Importando Input Uniform...")
    Importar_Input_Uniform(InfoModelo, cursor)


    progress_recorder.set_progress(18, etapas, "Importando Input Title...")
    Importar_Input_Title(InfoModelo, cursor)


    progress_recorder.set_progress(19, etapas, "Importando Sif e Tees...")
    Importar_Input_SifTees(InfoModelo, cursor)

    progress_recorder.set_progress(20, etapas, "Importando Input Rigids...")
    Importar_Input_Rigids(InfoModelo, cursor)

    progress_recorder.set_progress(21, etapas, "Importando Input Restraints...")
    Importar_Input_Restraints(InfoModelo, cursor)

    progress_recorder.set_progress(22, etapas, "Importando Input Reducers...")
    Importar_Input_Reducers(InfoModelo, cursor)

    progress_recorder.set_progress(23, etapas, "Importando Input Offsets...")
    Importar_Input_Offsets(InfoModelo, cursor)

    progress_recorder.set_progress(24, etapas, "Importando Nozzle PD5500...")
    Importar_Input_Nozzles_PD5500(InfoModelo, cursor)

    progress_recorder.set_progress(25, etapas, "Importando Nozzle WRC297...")
    Importar_Input_Nozzles_WRC297(InfoModelo, cursor)

    progress_recorder.set_progress(26, etapas, "Importando Nozzle Custom...")
    Importar_Input_Nozzles_Custom(InfoModelo, cursor)

    progress_recorder.set_progress(27, etapas, "Importando Nozzle API650...")
    Importar_Input_Nozzles_API650(InfoModelo, cursor)

    progress_recorder.set_progress(28, etapas, "Importando Nodal Coordinates...")
    Importar_Input_Nodal_Coordinates(InfoModelo, cursor)

    progress_recorder.set_progress(29, etapas, "Importando Input Hangers...")
    Importar_Input_Hangers(InfoModelo, cursor)

    progress_recorder.set_progress(30, etapas, "Importando Input Flanges...")
    Importar_Input_Flanges(InfoModelo, cursor)

    progress_recorder.set_progress(31, etapas, "Importando Forc Mnt...")
    Importar_Input_Forc_Mnt(InfoModelo, cursor)

    progress_recorder.set_progress(32, etapas, "Importando Expansion Joint...")
    Importar_Input_ExpJ(InfoModelo, cursor)

    progress_recorder.set_progress(33, etapas, "Importando Equipment...")
    Importar_Input_Equipment(InfoModelo, cursor)

    progress_recorder.set_progress(34, etapas, "Importando Input Displacement...")
    Importar_Input_Displacement(InfoModelo, cursor)

    progress_recorder.set_progress(35, etapas, "Importando Input Control...")
    Importar_Input_Control(InfoModelo, cursor)

    progress_recorder.set_progress(36, etapas, "Importando Bends...")
    Importar_Input_Bends(InfoModelo, cursor)

    progress_recorder.set_progress(37, etapas, "Importando Restraint Types...")
    Importar_RestraintTypes(InfoModelo, cursor)

    conn.close()

    ##APAGAR ARQUIVO
    progress_recorder.set_progress(etapas, etapas, "Apagando arquivo base e finalizando...")
    os.remove(Caminho)
    return ' '

def Importar_Units(InfoModelo, cursor):
    cursor.execute('select * from INPUT_UNITS')
    for row in cursor.fetchall():
        tabela = InputUnits()
        tabela.ddsid = InfoModelo
        tabela.insul_density = row.INSUL_DENSITY
        tabela.length = row.LENGTH
        tabela.mass_dyn = row.MASS_DYN
        tabela.moment_in = row.MOMENT_IN
        tabela.moment_out = row.MOMENT_OUT
        tabela.gload = row.GLOAD
        tabela.fluid_density = row.FLUID_DENSITY
        tabela.ccomplen = row.CCOMPLEN
        tabela.cdiameter = row.CDIAMETER
        tabela.cemod = row.CEMOD
        tabela.celevation = row.CELEVATION
        tabela.cforce = row.CFORCE
        tabela.cfdens = row.CFDENS
        tabela.cgload = row.CGLOAD
        tabela.cidens = row.CIDENS
        tabela.clength = row.CLENGTH
        tabela.cmass_dyn = row.CMASS_DYN
        tabela.cmoment_in = row.CMOMENT_IN
        tabela.cmoment_out = row.CMOMENT_OUT
        tabela.comp_len = row.COMP_LEN
        tabela.cpdens = row.CPDENS
        tabela.cpressure = row.CPRESSURE
        tabela.crotstiff = row.CROTSTIFF
        tabela.cstress = row.CSTRESS
        tabela.ctemp = row.CTEMP
        tabela.cthickness = row.CTHICKNESS
        tabela.ctrans = row.CTRANS
        tabela.cunifload = row.CUNIFLOAD
        tabela.cwload = row.CWLOAD
        tabela.diameter = row.DIAMETER
        tabela.elevation = row.ELEVATION
        tabela.emodulus = row.EMODULUS
        tabela.force = row.FORCE
        tabela.pipe_density = row.PIPE_DENSITY
        tabela.pressure = row.PRESSURE
        tabela.rot_stiff = row.ROT_STIFF
        tabela.stress = row.STRESS
        tabela.temp = row.TEMP
        tabela.thickness = row.THICKNESS
        tabela.trans = row.TRANS
        tabela.unif_load = row.UNIF_LOAD
        tabela.wind_load = row.WIND_LOAD
        instance_variables = vars(tabela)
        for key in instance_variables:
            if(getattr(tabela, key) is None and key != "id"):
                setattr(tabela, key, 0);
        tabela.save()

def Importar_IBEL_DATA(InfoModelo, cursor):
    list = []
    cursor.execute('select * from INPUT_BASIC_ELEMENT_DATA')
    for row in cursor.fetchall():
        ibel = IbelData()
        ibel.ddsid = InfoModelo
        columns = [column[0] for column in cursor.description]
        ibel.allow_ptr = row.ALLOW_PTR
        ibel.bend_ptr = row.BEND_PTR
        ibel.clad_density = row.CLAD_DENSITY
        ibel.clad_thk = row.CLAD_THK
        ibel.corr_allow = row.CORR_ALLOW
        ibel.delta_x = row.DELTA_X
        ibel.delta_y = row.DELTA_Y
        ibel.delta_z = row.DELTA_Z
        ibel.diameter = row.DIAMETER
        ibel.disp_ptr = row.DISP_PTR
        if "ELEMENT_NAME" in columns:
            ibel.element_name = row.ELEMENT_NAME
        ibel.eoff_ptr = row.EOFF_PTR
        ibel.expj_ptr = row.EXPJ_PTR
        ibel.flange_ptr = row.FLANGE_PTR
        ibel.fluid_density = row.FLUID_DENSITY
        ibel.forcmnt_ptr = row.FORCMNT_PTR
        ibel.from_node = row.FROM_NODE
        ibel.from_node_name = row.FROM_NODE_NAME
        ibel.hgr_ptr = row.HGR_PTR
        ibel.hydro_pressure = row.HYDRO_PRESSURE
        ibel.insul_clad_u_w = row.INSUL_CLAD_UNIT_WEIGHT
        ibel.insul_density = row.INSUL_DENSITY
        ibel.insul_thick = row.INSUL_THICK
        ibel.int_ptr = row.INT_PTR
        ibel.line_no = row.LINE_NO
        ibel.material_name = row.MATERIAL_NAME
        ibel.material_num = row.MATERIAL_NUM
        ibel.mill_tol_minus = row.MILL_TOL_MINUS
        ibel.mill_tol_plus = row.MILL_TOL_PLUS
        ibel.noz_ptr = row.NOZ_PTR
        ibel.pipe_density = row.PIPE_DENSITY
        ibel.pressure1 = row.PRESSURE1
        ibel.pressure2 = row.PRESSURE2
        ibel.reducer_ptr = row.REDUCER_PTR
        ibel.refract_density = row.REFRACT_DENSITY
        ibel.refract_thk = row.REFRACT_THK
        ibel.rest_ptr = row.REST_PTR
        ibel.rigid_ptr = row.RIGID_PTR
        ibel.seam_weld = row.SEAM_WELD
        ibel.temp_exp_c1 = row.TEMP_EXP_C1
        ibel.temp_exp_c2 = row.TEMP_EXP_C2
        ibel.to_node = row.TO_NODE
        ibel.to_node_name = row.TO_NODE_NAME
        ibel.uload_ptr = row.ULOAD_PTR
        ibel.wall_thick = row.WALL_THICK
        ibel.wload_ptr = row.WLOAD_PTR
        list.append(ibel)
    IbelData.objects.bulk_create(list)

def Importar_Output_Hangers(InfoModelo, cursor):
    list = []
    cursor.execute('select * from OUTPUT_HANGERS')
    for row in cursor.fetchall():
        tabela = OutputHangers()
        tabela.ddsid = InfoModelo
        tabela.ac_install_load = row.AC_INSTALL_LOAD
        if (tabela.ac_install_load == None):
            tabela.ac_install_load = 0;
        tabela.load_units = row.LOAD_UNITS
        if (tabela.load_units == None):
            tabela.load_units = 0;
        tabela.load_variation = row.LOAD_VARIATION
        if (tabela.load_variation == None):
            tabela.load_variation = 0;
        tabela.manuf = row.MANUF
        tabela.movement_units = row.MOVEMENT_UNITS
        tabela.node = row.NODE
        tabela.numreq = row.NUMREQ
        tabela.fignum = row.FIGNUM
        tabela.hgr_guid = row.HGR_GUID
        tabela.design_info = row.DESIGN_INFO
        tabela.hgr_tag = row.HGR_TAG
        tabela.hor_movement = row.HOR_MOVEMENT
        if (tabela.hor_movement == None):
            tabela.hor_movement = 0;
        tabela.hor_movement_lateral = row.HOR_MOVEMENT_LATERAL
        if (tabela.hor_movement_lateral == None):
            tabela.hor_movement_lateral = 0;
        tabela.hor_movement_axial = row.HOR_MOVEMENT_AXIAL
        if (tabela.hor_movement_axial == None):
            tabela.hor_movement_axial = 0;
        tabela.hot_load = row.HOT_LOAD
        if (tabela.hot_load == None):
            tabela.hot_load = 0;
        tabela.size = row.SIZE
        if (tabela.size == None):
            tabela.size = 0;
        tabela.spring_rate = row.SPRING_RATE
        if (tabela.spring_rate == None):
            tabela.spring_rate = 0;
        tabela.spring_units = row.SPRING_UNITS
        if (tabela.spring_units == None):
            tabela.spring_units = 0;
        tabela.th_install_load = row.TH_INSTALL_LOAD
        if (tabela.th_install_load == None):
            tabela.th_install_load = 0;
        tabela.vert_movement = row.VERT_MOVEMENT
        if (tabela.vert_movement == None):
            tabela.vert_movement = 0;
        list.append(tabela)
    OutputHangers.objects.bulk_create(list)

def Importar_Input_Hangers(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_HANGERS")
    for row in cursor.fetchall():
        tabela = InputHangers()
        tabela.ddsid = InfoModelo
        tabela.avail_space = row.AVAIL_SPACE
        tabela.cnode = row.CNODE
        tabela.cold_load = row.COLD_LOAD
        tabela.const_eff_load = row.CONST_EFF_LOAD
        tabela.doftype1 = row.DOFTYPE1
        tabela.doftype2 = row.DOFTYPE2
        tabela.freeanchor1 = row.FREEANCHOR1
        tabela.freeanchor2 = row.FREEANCHOR2
        tabela.hanger_ptr = row.HANGER_PTR
        tabela.hgr_guid = row.HGR_GUID
        tabela.hgr_table = row.HGR_TABLE
        tabela.hgr_tag = row.HGR_TAG
        tabela.hot_load = row.HOT_LOAD
        tabela.load_var = row.LOAD_VAR
        tabela.max_travel = row.MAX_TRAVEL
        tabela.multi_lc = row.MULTI_LC
        tabela.node = row.NODE
        tabela.num_hgr = row.NUM_HGR
        tabela.rigid_sup = row.RIGID_SUP
        tabela.short_range = row.SHORT_RANGE
        list.append(tabela)
    InputHangers.objects.bulk_create(list)

def Importar_RestraintTypes(InfoModelo, cursor):
    list = []
    cursor.execute("select * from RESTRAINT_TYPES")
    for row in cursor.fetchall():
        tabela = RestraintTypes()
        tabela.ddsid = InfoModelo
        tabela.res_typeid = row.RES_TYPEID
        tabela.res_type = row.RES_TYPE
        list.append(tabela)
    RestraintTypes.objects.bulk_create(list)

def Importar_Input_Bends(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_BENDS")
    for row in cursor.fetchall():
        tabela = InputBends()
        tabela.ddsid = InfoModelo
        tabela.angle1 = row.ANGLE1
        tabela.angle2 = row.ANGLE2
        tabela.angle3 = row.ANGLE3
        tabela.bend_ptr = row.BEND_PTR
        tabela.fit_thick = row.FIT_THICK
        tabela.kfactor = row.KFACTOR
        tabela.node1 = row.NODE1
        tabela.node2 = row.NODE2
        tabela.node3 = row.NODE3
        tabela.num_miter = row.NUM_MITER
        tabela.radius = row.RADIUS
        tabela.seam_weld = row.SEAM_WELD
        tabela.type = row.TYPE
        tabela.wi_factor = row.WI_FACTOR
        list.append(tabela)

    InputBends.objects.bulk_create(list)

def Importar_Input_Control(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_CONTROL")
    for row in cursor.fetchall():
        columns = [column[0] for column in cursor.description]
        tabela = InputControl()
        tabela.ddsid = InfoModelo
        tabela.version = row.VERSION
        tabela.nohgrs = row.NOHGRS
        if "NORTH_X" in columns: tabela.north_x = row.NORTH_X
        if "NORTH_Y" in columns: tabela.north_y = row.NORTH_Y
        if "NORTH_Z" in columns: tabela.north_z = row.NORTH_Z
        tabela.numallow = row.NUMALLOW
        tabela.numbend = row.NUMBEND
        tabela.numdisp = row.NUMDISP
        tabela.numeleoff = row.NUMELEOFF
        tabela.numelt = row.NUMELT
        tabela.numexpjnt = row.NUMEXPJNT
        tabela.numflange = row.NUMFLANGE
        tabela.numforcmnt = row.NUMFORCMNT
        tabela.numrigid = row.NUMRIGID
        tabela.numisect = row.NUMISECT
        tabela.numnoz = row.NUMNOZ
        tabela.numrest = row.NUMREST
        tabela.numunfload = row.NUMUNFLOAD
        tabela.numwind = row.NUMWIND
        tabela.vert_i = row.VERT_I
        tabela.vert_j = row.VERT_J
        tabela.vert_k = row.VERT_K
        if (tabela.north_x == None): tabela.north_x = 0;
        if (tabela.north_y == None): tabela.north_y = 0;
        if (tabela.north_z == None): tabela.north_z = 0;
        list.append(tabela)

    InputControl.objects.bulk_create(list)

def Importar_Input_Displacement(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_DISPLMNT")
    for row in cursor.fetchall():
        tabela = InputDisplmnt()
        tabela.ddsid = InfoModelo
        tabela.disp_num = row.DISP_NUM
        tabela.disp_ptr = row.DISP_PTR
        tabela.dx = row.DX
        tabela.dy = row.DY
        tabela.dz = row.DZ
        tabela.node_num = row.NODE_NUM
        tabela.rx = row.RX
        tabela.ry = row.RY
        tabela.rz = row.RZ
        tabela.vector_num = row.VECTOR_NUM
        list.append(tabela)

    InputDisplmnt.objects.bulk_create(list)

def Importar_Input_Equipment(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_EQUIPMENT")
    for row in cursor.fetchall():
        tabela = InputEquipment()
        tabela.ddsid = InfoModelo
        tabela.cosx1 = row.COSX1
        tabela.cosx2 = row.COSX2
        tabela.cosy1 = row.COSY1
        tabela.cosy2 = row.COSY2
        tabela.cosz1 = row.COSZ1
        tabela.cosz2 = row.COSZ2
        tabela.eqp_ptr = row.EQP_PTR
        tabela.fx1 = row.FX1
        tabela.fx2 = row.FX2
        tabela.fy1 = row.FY1
        tabela.fy2 = row.FY2
        tabela.fz1 = row.FZ1
        tabela.fz2 = row.FZ2
        tabela.method1 = row.METHOD1
        tabela.method2 = row.METHOD2
        tabela.mx1 = row.MX1
        tabela.mx2 = row.MX2
        tabela.my1 = row.MY1
        tabela.my2 = row.MY2
        tabela.mz1 = row.MZ1
        tabela.mz2 = row.MZ2
        tabela.node1 = row.NODE1
        tabela.node2 = row.NODE2
        tabela.rating1 = row.RATING1
        tabela.rating2 = row.RATING2
        list.append(tabela)

    InputEquipment.objects.bulk_create(list)

def Importar_Input_ExpJ(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_EXPJT")
    for row in cursor.fetchall():
        tabela = InputExpjt()
        tabela.ddsid = InfoModelo
        tabela.axial_stif = row.AXIAL_STIF
        tabela.bel_dia = row.BEL_DIA
        tabela.bend_stif = row.BEND_STIF
        tabela.expjt_ptr = row.EXPJT_PTR
        tabela.tors_stif = row.TORS_STIF
        tabela.trans_stif = row.TRANS_STIF
        list.append(tabela)

    InputExpjt.objects.bulk_create(list)

def Importar_Input_Forc_Mnt(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_FORCMNT")
    for row in cursor.fetchall():
        tabela = InputForcmnt()
        tabela.ddsid = InfoModelo
        tabela.forcmnt_num = row.FORCMNT_NUM
        tabela.forcmnt_ptr = row.FORCMNT_PTR
        tabela.fx = row.FX
        tabela.fy = row.FY
        tabela.fz = row.FZ
        tabela.mx = row.MX
        tabela.my = row.MY
        tabela.mz = row.MZ
        tabela.node_num = row.NODE_NUM
        tabela.vector_num = row.VECTOR_NUM

        list.append(tabela)
    InputForcmnt.objects.bulk_create(list)

def Importar_Input_Flanges(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_FLANGES")
    for row in cursor.fetchall():
        tabela = InputFlanges()
        tabela.ddsid = InfoModelo
        tabela.bolt_area = row.BOLT_AREA
        tabela.bolt_circle_dia = row.BOLT_CIRCLE_DIA
        tabela.class_grade = row.CLASS_GRADE
        tabela.flange_location = row.FLANGE_LOCATION
        tabela.flg_ptr = row.FLG_PTR
        tabela.gasket_diameter = row.GASKET_DIAMETER
        tabela.method  = row.METHOD
        tabela.pressure1 = row.PRESSURE1
        tabela.pressure2 = row.PRESSURE2
        tabela.pressure3 = row.PRESSURE3
        tabela.pressure4 = row.PRESSURE4
        tabela.pressure5 = row.PRESSURE5
        tabela.pressure6 = row.PRESSURE6
        tabela.pressure7 = row.PRESSURE7
        tabela.pressure8 = row.PRESSURE8
        tabela.pressure9 = row.PRESSURE9
        tabela.pressure10 = row.PRESSURE10
        tabela.pressure11 = row.PRESSURE11
        tabela.pressure12 = row.PRESSURE12
        tabela.pressure13 = row.PRESSURE13
        tabela.pressure14 = row.PRESSURE14
        tabela.pressure15 = row.PRESSURE15
        tabela.pressure16 = row.PRESSURE16
        tabela.pressure17 = row.PRESSURE17
        tabela.pressure18 = row.PRESSURE18
        tabela.pressure19 = row.PRESSURE19
        tabela.pressure20 = row.PRESSURE20
        tabela.pressure21 = row.PRESSURE21
        tabela.pressure22 = row.PRESSURE22
        tabela.pressure23 = row.PRESSURE23
        tabela.pressure24 = row.PRESSURE24
        tabela.sy1 = row.SY1
        tabela.sy2 = row.SY2
        tabela.sy3 = row.SY3
        tabela.sy4 = row.SY4
        tabela.sy5 = row.SY5
        tabela.sy6 = row.SY6
        tabela.sy7 = row.SY7
        tabela.sy8 = row.SY8
        tabela.sy9 = row.SY9
        tabela.sy_cold = row.SY_COLD
        tabela.temperature1 = row.TEMPERATURE1
        tabela.temperature2 = row.TEMPERATURE2
        tabela.temperature3 = row.TEMPERATURE3
        tabela.temperature4 = row.TEMPERATURE4
        tabela.temperature5 = row.TEMPERATURE5
        tabela.temperature6 = row.TEMPERATURE6
        tabela.temperature7 = row.TEMPERATURE7
        tabela.temperature8 = row.TEMPERATURE8
        tabela.temperature9 = row.TEMPERATURE9
        tabela.temperature10 = row.TEMPERATURE10
        tabela.temperature11 = row.TEMPERATURE11
        tabela.temperature12 = row.TEMPERATURE12
        tabela.temperature13 = row.TEMPERATURE13
        tabela.temperature14 = row.TEMPERATURE14
        tabela.temperature15 = row.TEMPERATURE15
        tabela.temperature16 = row.TEMPERATURE16
        tabela.temperature17 = row.TEMPERATURE17
        tabela.temperature18 = row.TEMPERATURE18
        tabela.temperature19 = row.TEMPERATURE19
        tabela.temperature20 = row.TEMPERATURE20
        tabela.temperature21 = row.TEMPERATURE21
        tabela.temperature22 = row.TEMPERATURE22
        tabela.temperature23 = row.TEMPERATURE23
        tabela.temperature24 = row.TEMPERATURE24
        list.append(tabela)
    InputFlanges.objects.bulk_create(list)

def Importar_Sif_Tee_Types(InfoModelo, cursor):
    list = []
    cursor.execute("select * from [SIF/TEE TYPE]")
    for row in cursor.fetchall():
        tabela = SifOrTeeType()
        tabela.ddsid = InfoModelo
        tabela.siftypeid = row.SIFTYPEID
        tabela.sif_tee_type = row.SIF_TEE_TYPE
        list.append(tabela)
    SifOrTeeType.objects.bulk_create(list)

def Importar_Input_Offsets(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_OFFSETS")
    for row in cursor.fetchall():
        tabela = InputOffsets()
        tabela.ddsid = InfoModelo
        tabela.fromx = row.FROMX
        tabela.fromy = row.FROMY
        tabela.fromz = row.FROMZ
        tabela.offsets_ptr = row.OFFSETS_PTR
        tabela.tox = row.TOX
        tabela.toy = row.TOY
        tabela.toz = row.TOZ
        list.append(tabela)
    InputOffsets.objects.bulk_create(list)

def Importar_Input_Nodal_Coordinates(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_NODAL_COORDINATES")
    for row in cursor.fetchall():
        tabela = InputNodalCoordinates()
        tabela.ddsid = InfoModelo
        tabela.from_node = row.FROM_NODE
        tabela.from_node_x = row.FROM_NODE_X
        tabela.from_node_y = row.FROM_NODE_Y
        tabela.from_node_z = row.FROM_NODE_Z
        tabela.to_node = row.TO_NODE
        tabela.to_node_x = row.TO_NODE_X
        tabela.to_node_y = row.TO_NODE_Y
        tabela.to_node_z = row.TO_NODE_Z
        list.append(tabela)
    InputNodalCoordinates.objects.bulk_create(list)

def Importar_Input_Nozzles_API650(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_NOZZLES_API650")
    for row in cursor.fetchall():
        tabela = InputNozzlesApi650()
        tabela.ddsid = InfoModelo
        tabela.deltat = row.DELTAT
        tabela.emod = row.EMOD
        tabela.fluid_height = row.FLUID_HEIGHT
        tabela.fluid_sg = row.FLUID_SG
        tabela.nozzle_node = row.NOZZLE_NODE
        tabela.noz_height = row.NOZ_HEIGHT
        tabela.noz_od = row.NOZ_OD
        tabela.noz_ptr = row.NOZ_PTR
        tabela.noz_wt = row.NOZ_WT
        tabela.reinforce = row.REINFORCE
        tabela.tank_node = row.TANK_NODE
        tabela.tank_od = row.TANK_OD
        tabela.tank_wt = row.TANK_WT
        tabela.therm_exp_coeff = row.THERM_EXP_COEFF

        list.append(tabela)
    InputNozzlesApi650.objects.bulk_create(list)

def Importar_Input_Nozzles_Custom(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_NOZZLES_CUSTOM")
    for row in cursor.fetchall():
        tabela = InputNozzlesCustom()
        tabela.ddsid = InfoModelo
        tabela.axial_tran_stiff = row.AXIAL_TRANSLATION_STIFFNESS
        tabela.in_plane_bend_stiff = row.IN_PLANE_BENDING_STIFFNESS
        tabela.material_name = row.MATERIAL_NAME
        tabela.nozzle_node = row.NOZZLE_NODE
        tabela.noz_od = row.NOZ_OD
        tabela.noz_ptr = row.NOZ_PTR
        tabela.noz_wt = row.NOZ_WT
        tabela.out_plane_bend_stiff = row.OUT_PLANE_BENDING_STIFFNESS
        tabela.torsional_bend_stiff = row.TORSIONAL_BENDING_STIFFNESS
        tabela.vessel_node = row.VESSEL_NODE
        tabela.ves_cent_x = row.VES_CENT_X
        tabela.ves_cent_y = row.VES_CENT_Y
        tabela.ves_cent_z = row.VES_CENT_Z
        tabela.ves_mat = row.VES_MAT
        tabela.ves_od = row.VES_OD
        tabela.ves_rpt = row.VES_RPT
        tabela.ves_wt = row.VES_WT
        list.append(tabela)
    InputNozzlesCustom.objects.bulk_create(list)

def Importar_Input_Nozzles_WRC297(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_NOZZLES_WRC297")
    for row in cursor.fetchall():
        tabela = InputNozzlesWrc297()
        tabela.ddsid = InfoModelo
        tabela.ves_wt = row.VES_WT
        tabela.ves_temp = row.VES_TEMP
        tabela.ves_rpt = row.VES_RPT
        tabela.ves_od = row.VES_OD
        tabela.ves_mat = row.VES_MAT
        tabela.dist_head = row.DIST_HEAD
        tabela.dist_opp_head = row.DIST_OPP_HEAD
        tabela.material_name = row.MATERIAL_NAME
        tabela.nozzle_node = row.NOZZLE_NODE
        tabela.noz_od = row.NOZ_OD
        tabela.noz_ptr = row.NOZ_PTR
        tabela.vessel_node = row.VESSEL_NODE
        tabela.ves_cent_x = row.VES_CENT_X
        tabela.ves_cent_y = row.VES_CENT_Y
        tabela.ves_cent_z = row.VES_CENT_Z
        tabela.noz_wt = row.NOZ_WT
        list.append(tabela)
    InputNozzlesWrc297.objects.bulk_create(list)

def Importar_Input_Nozzles_PD5500(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_NOZZLES_PD5500")
    for row in cursor.fetchall():
        tabela = InputNozzlesPd5500()
        tabela.ddsid = InfoModelo
        tabela.ves_wt = row.VES_WT
        tabela.ves_temp = row.VES_TEMP
        tabela.ves_rpt = row.VES_RPT
        tabela.ves_od = row.VES_OD
        tabela.ves_mat = row.VES_MAT
        tabela.dist_head = row.DIST_HEAD
        tabela.dist_opp_head = row.DIST_OPP_HEAD
        tabela.material_name = row.MATERIAL_NAME
        tabela.nozzle_node = row.NOZZLE_NODE
        tabela.noz_od = row.NOZ_OD
        tabela.noz_ptr = row.NOZ_PTR
        tabela.vessel_node = row.VESSEL_NODE
        tabela.vessel_type = row.VESSEL_TYPE
        tabela.ves_cent_x = row.VES_CENT_X
        tabela.ves_cent_y = row.VES_CENT_Y
        tabela.ves_cent_z = row.VES_CENT_Z
        list.append(tabela)
    InputNozzlesPd5500.objects.bulk_create(list)

def Importar_Input_Reducers(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_REDUCERS")
    for row in cursor.fetchall():
        tabela = InputReducers()
        tabela.ddsid = InfoModelo
        tabela.alpha = row.ALPHA
        tabela.diameter2 = row.DIAMETER2
        tabela.r1 = row.R1
        tabela.r2 = row.R2
        tabela.red_ptr = row.RED_PTR
        tabela.thickness2 = row.THICKNESS2
        list.append(tabela)
    InputReducers.objects.bulk_create(list)

def Importar_Input_Restraints(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_RESTRAINTS")
    for row in cursor.fetchall():
        columns = [column[0] for column in cursor.description]
        tabela = InputRestraints()
        tabela.ddsid = InfoModelo
        tabela.cnode = row.CNODE
        tabela.fric_coef = row.FRIC_COEF
        tabela.gap = row.GAP
        tabela.node_name = row.NODE_NAME
        tabela.node_num = row.NODE_NUM
        tabela.rest_ptr = row.REST_PTR
        if("RES_GUID" in columns):
            tabela.res_guid = row.RES_GUID
        if("RES_TAG" in columns):
            tabela.res_tag = row.RES_TAG
        tabela.res_typeid = row.RES_TYPEID
        tabela.stiffness = row.STIFFNESS
        tabela.xcosine = row.XCOSINE
        tabela.ycosine = row.YCOSINE
        tabela.zcosine = row.ZCOSINE
        list.append(tabela)
    InputRestraints.objects.bulk_create(list)

def Importar_Input_Rigids(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_RIGIDS")
    for row in cursor.fetchall():
        columns = [column[0] for column in cursor.description]
        tabela = InputRigids()
        tabela.ddsid = InfoModelo
        tabela.rigid_ptr = row.RIGID_PTR
        if "RIGID_TYPE" in columns: tabela.rigid_type = row.RIGID_TYPE
        tabela.rigid_wgt = row.RIGID_WGT
        list.append(tabela)
    InputRigids.objects.bulk_create(list)

def Importar_Input_Uniform(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_UNIFORM")
    for row in cursor.fetchall():
        tabela = InputUniform()
        tabela.ddsid = InfoModelo
        tabela.unif_ptr = row.UNIF_PTR
        tabela.utype = row.UTYPE
        tabela.ux = row.UX
        tabela.uy = row.UY
        tabela.uz = row.UZ
        tabela.vector_num = row.VECTOR_NUM
        list.append(tabela)
    InputUniform.objects.bulk_create(list)

def Importar_Input_Title(InfoModelo, cursor):
    cursor.execute("select * from INPUT_TITLE")
    for row in cursor.fetchall():
        tabela = InputTitle()
        tabela.ddsid = InfoModelo
        tabela.title = row.TITLE
        tabela.save()

def Importar_Input_SifTees(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_SIFTEES")
    for row in cursor.fetchall():
        tabela = InputSiftees()
        tabela.ddsid = InfoModelo
        tabela.b1 = row.B1
        tabela.b2 = row.B2
        tabela.crotch = row.CROTCH
        tabela.fillet = row.FILLET
        tabela.ftg_ro = row.FTG_RO
        tabela.node = row.NODE
        tabela.pad_thk = row.PAD_THK
        tabela.sif_axial = row.SIF_AXIAL
        if not str(row.SIF_AXIAL).isnumeric():
           tabela.sif_axial = -1.01010000705719
        tabela.sif_in = row.SIF_IN
        if not str(row.SIF_IN).isnumeric():
           tabela.sif_in = -1.01010000705719
        tabela.sif_num = row.SIF_NUM
        if not str(row.SIF_NUM).isnumeric():
           tabela.sif_num = -1.01010000705719
        tabela.sif_out = row.SIF_OUT
        if not str(row.SIF_OUT).isnumeric():
           tabela.sif_out = -1.01010000705719
        tabela.sif_pressure = row.SIF_PRESSURE
        if not str(row.SIF_PRESSURE).isnumeric():
           tabela.sif_pressure = -1.01010000705719
        tabela.sif_ptr = row.SIF_PTR
        if not str(row.SIF_PTR).isnumeric():
           tabela.sif_ptr = -1.01010000705719
        tabela.sif_torsion = row.SIF_TORSION
        if not str(row.SIF_TORSION).isnumeric():
           tabela.sif_torsion = -1.01010000705719
        tabela.stressindex_ia = row.STRESSINDEX_Ia
        tabela.stressindex_iin = row.STRESSINDEX_Iin
        tabela.stressindex_iout = row.STRESSINDEX_Iout
        tabela.stressindex_ipr = row.STRESSINDEX_Ipr
        tabela.stressindex_it = row.STRESSINDEX_It
        tabela.type = row.TYPE
        tabela.weld_d = row.WELD_d
        tabela.weld_id = row.WELD_ID
        #print(tabela.ddsid, tabela.b1, tabela.b2, tabela.crotch, tabela.fillet, tabela.ftg_ro, tabela.node, tabela.pad_thk, tabela.sif_axial, tabela.sif_in, tabela.sif_num, tabela.sif_out)
        #print(tabela.sif_pressure, tabela.sif_ptr, tabela.sif_torsion, tabela.stressindex_ia, tabela.stressindex_iin, tabela.stressindex_iout, tabela.stressindex_ipr, tabela.stressindex_ipr, tabela.stressindex_it)
        #print(tabela.type, tabela.weld_d, tabela.weld_id)
        #tabela.save();
        list.append(tabela)
    InputSiftees.objects.bulk_create(list)

def Importar_Input_Wind(InfoModelo, cursor):
    list = []
    cursor.execute("select * from INPUT_WIND")
    for row in cursor.fetchall():
        tabela = InputWind()
        tabela.ddsid = InfoModelo
        tabela.entry_type = row.ENTRY_TYPE
        tabela.wadd_mass = row.WADD_MASS
        tabela.wind_ptr = row.WIND_PTR
        tabela.wlift_coeff = row.WLIFT_COEFF
        tabela.wmar_growth = row.WMAR_GROWTH
        tabela.wmar_growth_density = row.WMAR_GROWTH_DENSITY
        tabela.wshap_wdrc = row.WSHAP_WDRC
        list.append(tabela)
    InputWind.objects.bulk_create(list)

def Importar_Input_User_Nodal_Coordinates(InfoModelo, cursor):
    cursor.execute("select * from INPUT_USER_NODAL_COORDINATES")
    for row in cursor.fetchall():
        tabela = InputUserNodalCoordinates()
        tabela.ddsid = InfoModelo
        tabela.node = row.NODE
        tabela.node_x = row.NODE_X
        tabela.node_y = row.NODE_Y
        tabela.node_z = row.NODE_Z
        tabela.save()

def Importar_Output_Displacements(InfoModelo, cursor):
    list = []
    cursor.execute("select * from OUTPUT_DISPLACEMENTS")
    for row in cursor.fetchall():
        tabela = OutputDisplacements()
        tabela.ddsid = InfoModelo
        tabela.case = row.CASE
        tabela.dunits = row.DUNITS
        tabela.dx = row.DX
        tabela.dy = row.DY
        tabela.dz = row.DZ
        tabela.lcase_name = row.LCASE_NAME
        tabela.lcase_num = row.LCASE_NUM
        tabela.node = row.NODE
        tabela.runits = row.RUNITS
        tabela.rx = row.RX
        tabela.ry = row.RY
        tabela.rz = row.RZ
        list.append(tabela)
    OutputDisplacements.objects.bulk_create(list)

def Import_Global_Element_Forces(InfoModelo, cursor):
    list = []
    cursor.execute("select * from OUTPUT_GLOBAL_ELEMENT_FORCES")
    for row in cursor.fetchall():
        columns = [column[0] for column in cursor.description]
        tabela = OutputGlobalElementForces()
        tabela.ddsid = InfoModelo
        tabela.axial_forcef = row.AXIAL_FORCEF
        tabela.axial_forcet = row.AXIAL_FORCET
        tabela.bending_momentf = row.BENDING_MOMENTF
        tabela.bending_momentt = row.BENDING_MOMENTT
        tabela.case = row.CASE
        tabela.from_node = row.FROM_NODE
        if "ELEMENT_NAME" in columns:
            tabela.element_name = row.ELEMENT_NAME
        tabela.funits = row.FUNITS
        tabela.fxf = row.FXF
        tabela.fxt = row.FXT
        tabela.fyf = row.FYF
        tabela.fyt = row.FYT
        tabela.fzf = row.FZF
        tabela.fzt = row.FZT
        tabela.lcase_name = row.LCASE_NAME
        tabela.lcase_num = row.LCASE_NUM
        tabela.munits = row.MUNITS
        tabela.mxf = row.MXF
        tabela.mxt = row.MXT
        tabela.myf = row.MYF
        tabela.myt = row.MYT
        tabela.mzf = row.MZF
        tabela.mzt = row.MZT
        tabela.shear_forcef = row.SHEAR_FORCEF
        tabela.shear_forcet = row.SHEAR_FORCET
        tabela.torsion_momentf = row.TORSION_MOMENTF
        tabela.torsion_momentt = row.TORSION_MOMENTT
        tabela.to_node = row.TO_NODE
        list.append(tabela)
        #tabela.save()
    OutputGlobalElementForces.objects.bulk_create(list)

def Importar_Contents(InfoModelo, cursor):
    cursor.execute('select * from CONTENTS')
    for row in cursor.fetchall():
        tabela = Contents()
        tabela.ddsid = InfoModelo
        tabela.issue_no = row.ISSUE_NO
        tabela.jobname = row.JOBNAME
        tabela.save()

def Importar_Output_Restraints(InfoModelo, cursor):
    list = []
    cursor.execute('select * from OUTPUT_RESTRAINTS')
    for row in cursor.fetchall():
        columns = [column[0] for column in cursor.description]
        tabela = OutputRestraints()
        tabela.ddsid = InfoModelo
        tabela.lcase_name = row.LCASE_NAME
        tabela.lcase_num = row.LCASE_NUM
        tabela.munits = row.MUNITS
        tabela.mx = row.MX
        tabela.my = row.MY
        tabela.mz = row.MZ
        tabela.node = row.NODE
        tabela.case = row.CASE
        tabela.funits = row.FUNITS
        tabela.fy = row.FY
        tabela.fx = row.FX
        tabela.fz = row.FZ
        tabela.node_name = row.NODE_NAME
        tabela.resultantf = row.RESULTANTF
        tabela.resultantm = row.RESULTANTM
        if "RES_GUID" in columns:
            tabela.res_guid = row.RES_GUID
        if "RES_TAG" in columns:
            tabela.res_tag = row.RES_TAG
        tabela.type = row.TYPE
        list.append(tabela)
    OutputRestraints.objects.bulk_create(list)

def Importar_CVersion(InfoModelo, cursor):
    cursor.execute('select * from VERSION')
    for row in cursor.fetchall():
        tabela = Cversion()
        tabela.ddsid = InfoModelo
        tabela.version = row.VERSION
        tabela.save()

def Importar_Output_Stress(InfoModelo, cursor):
    list = []
    cursor.execute('select * from OUTPUT_STRESSES')
    for row in cursor.fetchall():
        columns = [column[0] for column in cursor.description]
        tabela = OutputStress()
        tabela.ddsid = InfoModelo
        tabela.lcase_num = row.LCASE_NUM
        tabela.lcase_name = row.LCASE_NAME
        tabela.piping_code = row.PIPING_CODE
        tabela.prct_strf = row.PRCT_STRF
        tabela.prct_strt = row.PRCT_STRT
        tabela.sifinf = row.SIFINF
        tabela.sifint = row.SIFINT
        tabela.sifoutf = row.SIFOUTF
        tabela.allow_stresst = row.ALLOW_STRESST
        tabela.axial_stressf = row.AXIAL_STRESSF
        tabela.allow_stressf = row.ALLOW_STRESSF
        tabela.axial_stresst = row.AXIAL_STRESST
        tabela.bending_stresst = row.BENDING_STRESST
        tabela.case = row.CASE
        tabela.bending_stressf = row.BENDING_STRESSF
        tabela.code_stressf = row.CODE_STRESSF
        tabela.code_stresst = row.CODE_STRESST
        tabela.check_status = row.CHECK_STATUS
        if "ELEMENT_NAME" in columns:
            tabela.element_name = row.ELEMENT_NAME
        tabela.hoop_stressf = row.HOOP_STRESSF
        tabela.hoop_stresst = row.HOOP_STRESST
        tabela.from_node = row.FROM_NODE
        tabela.sifoutt = row.SIFOUTT
        tabela.stress_units = row.STRESS_UNITS
        tabela.torsion_stressf = row.TORSION_STRESSF
        tabela.torsion_stresst = row.TORSION_STRESST
        tabela.to_node = row.TO_NODE
        tabela.tresdmaxf = row[15]
        tabela.tresdmaxt = row[25]
        list.append(tabela)
    OutputStress.objects.bulk_create(list)

def Importar_Output_Restraints_Summary(InfoModelo, cursor):
    list = []
    cursor.execute('select * from OUTPUT_RESTRAINTS_SUMMARY')
    for row in cursor.fetchall():
        columns = [column[0] for column in cursor.description]
        tabela = OutputRestraintsSummary()
        tabela.ddsid = InfoModelo
        tabela.type = row.TYPE
        if "RES_TAG" in columns:
            tabela.res_tag = row.RES_TAG
        if "RES_GUID" in columns:
            tabela.res_guid = row.RES_GUID
        tabela.resultantm = row.RESULTANTM
        tabela.resultantf = row.RESULTANTF
        tabela.node_name = row.NODE_NAME
        tabela.case = row.CASE
        tabela.funits = row.FUNITS
        tabela.fx = row.FX
        tabela.fy = row.FY
        tabela.fz = row.FZ
        tabela.lcase_name = row.LCASE_NAME
        tabela.lcase_num = row.LCASE_NUM
        tabela.munits = row.MUNITS
        tabela.mx = row.MX
        tabela.my = row.MY
        tabela.mz = row.MZ
        tabela.node = row.NODE
        list.append(tabela)
    OutputRestraintsSummary.objects.bulk_create(list)

def Criar_Info_Modelo(OS, Sistema, Revisao):
    infomodelo = Infoimports()
    infomodelo.os = OS
    infomodelo.sistema = Sistema
    infomodelo.revisão = Revisao
    infomodelo.dataenvio = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    return infomodelo

#comando para executar o celery: celery -A weba1 worker -l info -P threads

@shared_task(bind=True)
def Converter(self, OS, Sistema, Revisao, Arquivo):
    #print("Convertendo arquivo")
    etapas = 38
    progress_recorder = ProgressRecorder(self)
    Caminho = os.path.join(settings.MEDIA_ROOT, "a1flx/" + Arquivo)
    progress_recorder.set_progress(2, etapas, "Lendo Arquivo...")
    conn = pyodbc.connect("Driver={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + str(Caminho) + ';')

    cursor = conn.cursor()

    progress_recorder.set_progress(3, etapas, "Criando novo info de modelo...")
    InfoModelo = Criar_Info_Modelo(OS, Sistema, Revisao)
    InfoModelo.save()

    #print("OS: " + InfoModelo.os + " Sistema: " + InfoModelo.sistema + " Revisão: " + InfoModelo.revisão + " Data: " + InfoModelo.dataenvio)

    progress_recorder.set_progress(4, etapas, "Importando Input Units...")
    Importar_Units(InfoModelo, cursor)

    progress_recorder.set_progress(5, etapas, "Importando Input Basic Element Data...")
    Importar_IBEL_DATA(InfoModelo, cursor)

    progress_recorder.set_progress(6, etapas, "Importando Contents...")
    #Importar_Contents(InfoModelo, cursor)

    progress_recorder.set_progress(7, etapas, "Importando CVersion...")
    #Importar_CVersion(InfoModelo, cursor)

    progress_recorder.set_progress(8, etapas, "Importando Output Stresses...")
    Importar_Output_Stress(InfoModelo, cursor)

    progress_recorder.set_progress(9, etapas, "Importando Restraint Summary...")
    Importar_Output_Restraints_Summary(InfoModelo, cursor)

    progress_recorder.set_progress(10, etapas, "Importando Output Restraints...")
    Importar_Output_Restraints(InfoModelo, cursor)

    progress_recorder.set_progress(11, etapas, "Importando Output Hangers...")
    Importar_Output_Hangers(InfoModelo, cursor)

    progress_recorder.set_progress(12, etapas, "Importando Sif Tee Types...")
    Importar_Sif_Tee_Types(InfoModelo, cursor)

    progress_recorder.set_progress(13, etapas, "Importando Global Element Forces...")
    Import_Global_Element_Forces(InfoModelo, cursor)

    progress_recorder.set_progress(14, etapas, "Importando Output Displacements...")
    Importar_Output_Displacements(InfoModelo, cursor)

    progress_recorder.set_progress(15, etapas, "Importando Input Wind...")
    Importar_Input_Wind(InfoModelo, cursor)

    progress_recorder.set_progress(16, etapas, "Importando Input User Nodal Coordinates...")
    Importar_Input_User_Nodal_Coordinates(InfoModelo, cursor)

    progress_recorder.set_progress(17, etapas, "Importando Input Uniform...")
    Importar_Input_Uniform(InfoModelo, cursor)

    progress_recorder.set_progress(18, etapas, "Importando Input Title...")
    Importar_Input_Title(InfoModelo, cursor)

    progress_recorder.set_progress(19, etapas, "Importando Sif e Tees...")
    Importar_Input_SifTees(InfoModelo, cursor)

    progress_recorder.set_progress(20, etapas, "Importando Input Rigids...")
    Importar_Input_Rigids(InfoModelo, cursor)

    progress_recorder.set_progress(21, etapas, "Importando Input Restraints...")
    Importar_Input_Restraints(InfoModelo, cursor)

    progress_recorder.set_progress(22, etapas, "Importando Input Reducers...")
    Importar_Input_Reducers(InfoModelo, cursor)

    progress_recorder.set_progress(23, etapas, "Importando Input Offsets...")
    Importar_Input_Offsets(InfoModelo, cursor)

    progress_recorder.set_progress(24, etapas, "Importando Nozzle PD5500...")
    Importar_Input_Nozzles_PD5500(InfoModelo, cursor)

    progress_recorder.set_progress(25, etapas, "Importando Nozzle WRC297...")
    Importar_Input_Nozzles_WRC297(InfoModelo, cursor)

    progress_recorder.set_progress(26, etapas, "Importando Nozzle Custom...")
    Importar_Input_Nozzles_Custom(InfoModelo, cursor)

    progress_recorder.set_progress(27, etapas, "Importando Nozzle API650...")
    Importar_Input_Nozzles_API650(InfoModelo, cursor)

    progress_recorder.set_progress(28, etapas, "Importando Nodal Coordinates...")
    Importar_Input_Nodal_Coordinates(InfoModelo, cursor)

    progress_recorder.set_progress(29, etapas, "Importando Input Hangers...")
    Importar_Input_Hangers(InfoModelo, cursor)

    progress_recorder.set_progress(30, etapas, "Importando Input Flanges...")
    Importar_Input_Flanges(InfoModelo, cursor)

    progress_recorder.set_progress(31, etapas, "Importando Forc Mnt...")
    Importar_Input_Forc_Mnt(InfoModelo, cursor)

    progress_recorder.set_progress(32, etapas, "Importando Expansion Joint...")
    Importar_Input_ExpJ(InfoModelo, cursor)

    progress_recorder.set_progress(33, etapas, "Importando Equipment...")
    Importar_Input_Equipment(InfoModelo, cursor)

    progress_recorder.set_progress(34, etapas, "Importando Input Displacement...")
    Importar_Input_Displacement(InfoModelo, cursor)

    progress_recorder.set_progress(35, etapas, "Importando Input Control...")
    Importar_Input_Control(InfoModelo, cursor)

    progress_recorder.set_progress(36, etapas, "Importando Bends...")
    Importar_Input_Bends(InfoModelo, cursor)

    progress_recorder.set_progress(37, etapas, "Importando Restraint Types...")
    Importar_RestraintTypes(InfoModelo, cursor)

    conn.close()

    ##APAGAR ARQUIVO
    progress_recorder.set_progress(etapas, etapas, "Apagando arquivo base e finalizando...")
    os.remove(Caminho)
    return ' '
