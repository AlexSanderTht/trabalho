from django.db import models
from celery import shared_task, Task
from celery._state import _task_stack
from celery_progress.backend import ProgressRecorder
from django.utils import timezone
from os import path as ospath, mkdir
from time import sleep
from datetime import datetime,  timedelta
from django_celery_results.models import TaskResult
from pandas import ExcelFile, DataFrame
from numpy import nan
from pytz import timezone as tmz
from requests import get
from requests.auth import HTTPBasicAuth
from django.core.files.storage import FileSystemStorage
from django.conf import settings

from .ferramentas import Ferramentas



fs = FileSystemStorage(location=ospath.join(settings.STATIC_URL,'/static/templates'))

class TbTools(models.Model):
    tool_name = models.CharField(max_length=10)
    tool_version = models.CharField(max_length=10)


class TbRegisters(models.Model):
    tool_id = models.ForeignKey(TbTools, on_delete=models.CASCADE)
    register_date = models.DateField()


class TbReports(models.Model):
    register_id = models.ForeignKey(TbRegisters, on_delete=models.CASCADE)
    report_time = models.DateTimeField()
    report_duration = models.DurationField(null=True)
    report_length = models.IntegerField(null=True)
    report_ratio_ok = models.FloatField(null=True)#Documento foi processado com sucesso e não foram encontrados erros
    report_ratio_error = models.FloatField(null=True)#Documento foi processado com sucesso e erros foram encontrados
    report_ratio_fail = models.FloatField(null=True)#Documento não foi processado por falha no programa
    report_environment = models.CharField(max_length=30)
    report_path = models.CharField(max_length = 250,default="C:/Temp",editable=True) #Armazena o caminho completo para a pasta dos relatórios
    task_id = models.ForeignKey(TaskResult, on_delete=models.CASCADE)
    report_user = models.CharField(max_length=50)
    report_desc = models.CharField(max_length=20)
    
    
class TbDocuments(models.Model):
    report_id = models.ForeignKey(TbReports, on_delete=models.CASCADE)
    document_ext = models.CharField(max_length=5) #Extensão do documento
    document_name = models.CharField(max_length=25) #Código do documento no greendocs
    document_file = models.CharField(max_length=250)
    document_os = models.CharField(max_length=10)
    document_status = models.CharField(max_length=15)#Status da tarefa
    document_reason = models.CharField(max_length=50)#Requisição do greendocs
    document_disciplina =  models.CharField(max_length=35)#disciplina cadastrada no greendocs
    document_type = models.CharField(max_length=50)#Tipo do documento cadastrado no greendocs
    document_act = models.CharField(max_length=50)#Atividade do documento
    document_rev = models.CharField(max_length=7) #Revisão cadastrada do documento
    document_time = models.DateTimeField()
    document_dtime = models.DurationField() #Tempo total do documento


class TbListDocStatus(models.Model): #Armazena os status possíveis no documento
    status_list_doc = models.CharField(max_length = 50)


class TbListDoc(models.Model):
    list_doc_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE) #Recebe ID do documento acima
    list_doc_gr = models.CharField(max_length = 15) #GR do documento na revisão em questão
    list_doc_path = models.CharField(max_length = 250) #Pasta que não apaga.
    list_doc_date = models.DateField()#Data da gr
    list_doc_auth = models.CharField(max_length=50) #Author do documento


class TbErrors(models.Model):
    document_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)
    error_desc = models.CharField(max_length=250)
    error_item = models.IntegerField()
    error_expected_value = models.CharField(max_length=100)


class TbTipoItem(models.Model):
    """
    CLasse que cria a tabela dos tipos_item disponíveis
    """
    desc = models.CharField(max_length=50) #Descrição para os comboboxes
    num = models.IntegerField() #Cria os números do tipo item para URL


class TbDisciplina(models.Model):
    """
    Essa classe permite a criação de uma tabela que relaciona as disciplinas com os aprovadores.
    """
    disciplina_pt = models.CharField(max_length=50)
    disciplina_en = models.CharField(max_length=50)
    aprovador = models.CharField(max_length=50)


class TbFinalidades(models.Model):
    """
    Armazena a correspondência entre finalidades da andritz para as da A1
    """
    andritz = models.CharField(max_length=50)
    a1 = models.CharField(max_length=50)


class TbChaves(models.Model):
    """
    Tabela que armazena as chaves em função das tags
    """
    conj = models.CharField(max_length=50)
    bomb = models.CharField(max_length=50)


class TbHistory(models.Model):
    """
    Armazena o histórico de documentos com suas respectivas propriedades.
    """
    history_document_name = models.CharField(max_length=25) #Código da A1 para documentos.
    history_document_act = models.CharField(max_length=50) #Atividade do documento.
    history_document_rev = models.CharField(max_length=7)  # Revisão cadastrada do documento
    history_document_os = models.CharField(max_length=10)
    history_document_disciplina = models.CharField(max_length=35)  # disciplina cadastrada no greendocs
    history_document_type = models.CharField(max_length=50)  # Tipo do documento cadastrado no greendocs
    history_date = models.DateField()


class TbTemplates(models.Model):
    """
    Tabela para armazenamento dos templates de projetos, em função da PS e do Ambiente
    """
    template_ambiente = models.CharField(max_length=50) #Ambiente de cadastro, pode ser nome, depois relaciona
    template_os = models.CharField(max_length=10) #Os do documento em questão, após migração linkar com ID_OS
    template_path = models.ImageField(upload_to=fs) #Caminho do template em formato JPEG no servidor
    template_nome = models.CharField(max_length=50) #Nome do template em questão, ex: 'Template_Veolia_isometricos_A3_Extend'
    template_user = models.CharField(max_length=50) #Usuário que cadastrou aquele template
    template_tipo_item = models.CharField(max_length=50) #Tipo item daquele cadastro dentro do ambiente
    template_data = models.DateField() #Data de cadastro
    template_disc = models.CharField(max_length=50) #Disciplina do template cadastrado


class TbCrops(models.Model):
    """
    Armazena o corte do template em questão, com as posições e a propriedade
    """
    crop_id = models.ForeignKey(TbTemplates, on_delete=models.CASCADE)
    crop_atributo = models.CharField(max_length=50) #Atributo daquele campo em questão
    crop_x1 = models.IntegerField() #Posição inicial em X (Horizontal) do corte
    crop_x2 = models.IntegerField() #Posição final em X (Horizontal) do corte
    crop_y1 = models.IntegerField() #Posição inicial em Y (Vertical) do corte
    crop_y2 = models.IntegerField() #Posição final em Y (Vertical) do corte


class TbProjects(models.Model):
    """
    Tabela que armazena os projetos e seus respectivos números
    """
    projeto_nome = models.CharField(max_length=50) #Nome do projeto. Ex: WestRock né
    projeto_cod = models.IntegerField() #Código do projeto. Ex: 30084

######### Classes da flexibilidade - Proposta 03


class Upload(models.Model):
    image = models.FileField(upload_to='mdb', blank=True)
    os = models.CharField(max_length=50)
    sistema = models.CharField(max_length=50)
    revisao = models.CharField(max_length=50)
    substituir = models.CharField(max_length=50, blank=True)
    # image=models.ImageField(upload_to='images')
    def __str__(self):
        return str(self.pk)

class Contents(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    jobname = models.TextField(db_column='JOBNAME', blank=True, null=True)  # Field name made lowercase.
    issue_no = models.TextField(db_column='ISSUE_NO', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'CONTENTS'


class Cversion(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    version = models.TextField(db_column='VERSION', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'CVERSION'


class CargaPorApoioDados(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    normadimensional = models.CharField(db_column='NormaDimensional', max_length=45, blank=True, null=True)  # Field name made lowercase.
    material = models.CharField(db_column='Material', max_length=45, blank=True, null=True)  # Field name made lowercase.
    temperatura = models.FloatField(db_column='Temperatura', blank=True, null=True)  # Field name made lowercase.
    nps = models.CharField(db_column='NPS', max_length=45, blank=True, null=True)  # Field name made lowercase.
    dn = models.CharField(db_column='DN', max_length=45, blank=True, null=True)  # Field name made lowercase.
    od = models.FloatField(db_column='OD', blank=True, null=True)  # Field name made lowercase.
    sch = models.CharField(db_column='SCH', max_length=45, blank=True, null=True)  # Field name made lowercase.
    wall = models.FloatField(db_column='Wall', blank=True, null=True)  # Field name made lowercase.
    wpe = models.FloatField(db_column='Wpe', blank=True, null=True)  # Field name made lowercase.
    pesofluido = models.FloatField(db_column='PesoFluido', blank=True, null=True)  # Field name made lowercase.
    pesotubo = models.FloatField(db_column='PesoTubo', blank=True, null=True)  # Field name made lowercase.
    pesoisolamento = models.FloatField(db_column='PesoIsolamento', blank=True, null=True)  # Field name made lowercase.
    pesototalcomisolamento = models.FloatField(db_column='PesoTotalComIsolamento', blank=True, null=True)  # Field name made lowercase.
    relacaoodwall = models.FloatField(db_column='RelacaoODWall', blank=True, null=True)  # Field name made lowercase.
    vaomaximocriteriotensao = models.FloatField(db_column='VaoMaximoCriterioTensao', blank=True, null=True)  # Field name made lowercase.
    vaomaximocriterioflecha = models.FloatField(db_column='VaoMaximoCriterioFlecha', blank=True, null=True)  # Field name made lowercase.
    vaomaximo = models.FloatField(db_column='VaoMaximo', blank=True, null=True)  # Field name made lowercase.
    flechameiovao = models.FloatField(db_column='FlechaMeioVao', blank=True, null=True)  # Field name made lowercase.
    cargaemcadaapoio = models.FloatField(db_column='CargaEmCadaApoio', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Carga_Por_Apoio_Dados'


class IbelData(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    from_node_name = models.TextField(db_column='FROM_NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    to_node_name = models.TextField(db_column='TO_NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    line_no = models.TextField(db_column='LINE_NO', blank=True, null=True)  # Field name made lowercase.
    material_num = models.IntegerField(db_column='MATERIAL_NUM')  # Field name made lowercase.
    material_name = models.TextField(db_column='MATERIAL_NAME', blank=True, null=True)  # Field name made lowercase.
    bend_ptr = models.IntegerField(db_column='BEND_PTR')  # Field name made lowercase.
    rigid_ptr = models.IntegerField(db_column='RIGID_PTR')  # Field name made lowercase.
    expj_ptr = models.IntegerField(db_column='EXPJ_PTR')  # Field name made lowercase.
    rest_ptr = models.IntegerField(db_column='REST_PTR')  # Field name made lowercase.
    disp_ptr = models.IntegerField(db_column='DISP_PTR')  # Field name made lowercase.
    forcmnt_ptr = models.IntegerField(db_column='FORCMNT_PTR')  # Field name made lowercase.
    uload_ptr = models.IntegerField(db_column='ULOAD_PTR')  # Field name made lowercase.
    wload_ptr = models.IntegerField(db_column='WLOAD_PTR')  # Field name made lowercase.
    eoff_ptr = models.IntegerField(db_column='EOFF_PTR')  # Field name made lowercase.
    allow_ptr = models.IntegerField(db_column='ALLOW_PTR')  # Field name made lowercase.
    int_ptr = models.IntegerField(db_column='INT_PTR')  # Field name made lowercase.
    hgr_ptr = models.IntegerField(db_column='HGR_PTR')  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    reducer_ptr = models.IntegerField(db_column='REDUCER_PTR')  # Field name made lowercase.
    flange_ptr = models.IntegerField(db_column='FLANGE_PTR')  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.
    clad_density = models.FloatField(db_column='CLAD_DENSITY')  # Field name made lowercase.
    clad_thk = models.FloatField(db_column='CLAD_THK')  # Field name made lowercase.
    corr_allow = models.FloatField(db_column='CORR_ALLOW')  # Field name made lowercase.
    delta_x = models.FloatField(db_column='DELTA_X')  # Field name made lowercase.
    delta_y = models.FloatField(db_column='DELTA_Y')  # Field name made lowercase.
    delta_z = models.FloatField(db_column='DELTA_Z')  # Field name made lowercase.
    diameter = models.FloatField(db_column='DIAMETER')  # Field name made lowercase.
    fluid_density = models.FloatField(db_column='FLUID_DENSITY')  # Field name made lowercase.
    hydro_pressure = models.FloatField(db_column='HYDRO_PRESSURE')  # Field name made lowercase.
    insul_clad_u_w = models.FloatField(db_column='INSUL_CLAD_U_W')  # Field name made lowercase.
    insul_density = models.FloatField(db_column='INSUL_DENSITY')  # Field name made lowercase.
    insul_thick = models.FloatField(db_column='INSUL_THICK')  # Field name made lowercase.
    mill_tol_minus = models.FloatField(db_column='MILL_TOL_MINUS')  # Field name made lowercase.
    mill_tol_plus = models.FloatField(db_column='MILL_TOL_PLUS')  # Field name made lowercase.
    pipe_density = models.FloatField(db_column='PIPE_DENSITY')  # Field name made lowercase.
    pressure1 = models.FloatField(db_column='PRESSURE1')  # Field name made lowercase.
    pressure2 = models.FloatField(db_column='PRESSURE2')  # Field name made lowercase.
    refract_density = models.FloatField(db_column='REFRACT_DENSITY')  # Field name made lowercase.
    refract_thk = models.FloatField(db_column='REFRACT_THK')  # Field name made lowercase.
    seam_weld = models.FloatField(db_column='SEAM_WELD')  # Field name made lowercase.
    temp_exp_c1 = models.FloatField(db_column='TEMP_EXP_C1')  # Field name made lowercase.
    temp_exp_c2 = models.FloatField(db_column='TEMP_EXP_C2')  # Field name made lowercase.
    wall_thick = models.FloatField(db_column='WALL_THICK')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'IBEL_DATA'


class InputAllowables(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    allowbl_ptr = models.IntegerField(db_column='ALLOWBL_PTR')  # Field name made lowercase.
    case_num = models.IntegerField(db_column='CASE_NUM')  # Field name made lowercase.
    cold_allow = models.FloatField(db_column='COLD_ALLOW')  # Field name made lowercase.
    hot_allow = models.FloatField(db_column='HOT_ALLOW')  # Field name made lowercase.
    cyc_red_factor = models.FloatField(db_column='CYC_RED_FACTOR')  # Field name made lowercase.
    eff = models.FloatField(db_column='EFF')  # Field name made lowercase.
    sy = models.FloatField(db_column='SY')  # Field name made lowercase.
    hot_sy = models.FloatField(db_column='HOT_SY')  # Field name made lowercase.
    su = models.FloatField(db_column='SU')  # Field name made lowercase.
    hot_su = models.FloatField(db_column='HOT_SU')  # Field name made lowercase.
    fac = models.FloatField(db_column='FAC')  # Field name made lowercase.
    pmax = models.FloatField(db_column='PMAX')  # Field name made lowercase.
    piping_code = models.FloatField(db_column='PIPING_CODE')  # Field name made lowercase.
    buttweldcycles = models.FloatField(db_column='BUTTWELDCYCLES')  # Field name made lowercase.
    buttweldstress = models.FloatField(db_column='BUTTWELDSTRESS')  # Field name made lowercase.
    filletweldcycles = models.FloatField(db_column='FILLETWELDCYCLES')  # Field name made lowercase.
    filletweldstress = models.FloatField(db_column='FILLETWELDSTRESS')  # Field name made lowercase.
    app_p_ope_all_reduction = models.IntegerField(db_column='APP_P_OPE_ALL_REDUCTION')  # Field name made lowercase.
    allowbl_stress_indicator = models.TextField(db_column='ALLOWBL_STRESS_INDICATOR', blank=True, null=True)  # Field name made lowercase.
    design_factor = models.TextField(db_column='DESIGN_FACTOR', blank=True, null=True)  # Field name made lowercase.
    hoop_stress_factor = models.FloatField(db_column='HOOP_STRESS_FACTOR')  # Field name made lowercase.
    supp_rqr = models.IntegerField(db_column='SUPP_RQR')  # Field name made lowercase.
    mat_lp = models.IntegerField(db_column='MAT_LP')  # Field name made lowercase.
    alpha_h = models.FloatField(db_column='ALPHA_H')  # Field name made lowercase.
    alpha_fab = models.FloatField(db_column='ALPHA_FAB')  # Field name made lowercase.
    burst_ope = models.IntegerField(db_column='BURST_OPE')  # Field name made lowercase.
    burst_test = models.IntegerField(db_column='BURST_TEST')  # Field name made lowercase.
    collapse = models.IntegerField(db_column='COLLAPSE')  # Field name made lowercase.
    propbuck = models.IntegerField(db_column='PROPBUCK')  # Field name made lowercase.
    lcc = models.IntegerField(db_column='LCC')  # Field name made lowercase.
    dcc = models.IntegerField(db_column='DCC')  # Field name made lowercase.
    gamma_c = models.FloatField(db_column='GAMMA_C')  # Field name made lowercase.
    r = models.FloatField(db_column='R')  # Field name made lowercase.
    alpha_gw = models.FloatField(db_column='ALPHA_GW')  # Field name made lowercase.
    design_lt = models.FloatField(db_column='DESIGN_LT')  # Field name made lowercase.
    chemical_res = models.FloatField(db_column='CHEMICAL_RES')  # Field name made lowercase.
    curve_radius = models.FloatField(db_column='CURVE_RADIUS')  # Field name made lowercase.
    buried = models.IntegerField(db_column='BURIED')  # Field name made lowercase.
    ehb = models.FloatField(db_column='EHB')  # Field name made lowercase.
    df = models.FloatField(db_column='DF')  # Field name made lowercase.
    yd = models.FloatField(db_column='YD')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_ALLOWABLES'


class InputBends(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    bend_ptr = models.IntegerField(db_column='BEND_PTR')  # Field name made lowercase.
    radius = models.FloatField(db_column='RADIUS')  # Field name made lowercase.
    type = models.IntegerField(db_column='TYPE')  # Field name made lowercase.
    angle1 = models.FloatField(db_column='ANGLE1')  # Field name made lowercase.
    node1 = models.FloatField(db_column='NODE1')  # Field name made lowercase.
    angle2 = models.FloatField(db_column='ANGLE2')  # Field name made lowercase.
    node2 = models.FloatField(db_column='NODE2')  # Field name made lowercase.
    angle3 = models.FloatField(db_column='ANGLE3')  # Field name made lowercase.
    node3 = models.FloatField(db_column='NODE3')  # Field name made lowercase.
    num_miter = models.FloatField(db_column='NUM_MITER')  # Field name made lowercase.
    kfactor = models.FloatField(db_column='KFACTOR')  # Field name made lowercase.
    seam_weld = models.IntegerField(db_column='SEAM_WELD')  # Field name made lowercase.
    wi_factor = models.IntegerField(db_column='WI_FACTOR')  # Field name made lowercase.
    fit_thick = models.FloatField(db_column='FIT_THICK')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_BENDS'


class InputControl(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    numelt = models.IntegerField(db_column='NUMELT')  # Field name made lowercase.
    numnoz = models.IntegerField(db_column='NUMNOZ')  # Field name made lowercase.
    nohgrs = models.IntegerField(db_column='NOHGRS')  # Field name made lowercase.
    numbend = models.IntegerField(db_column='NUMBEND')  # Field name made lowercase.
    numrigid = models.IntegerField(db_column='NUMRIGID')  # Field name made lowercase.
    numexpjnt = models.IntegerField(db_column='NUMEXPJNT')  # Field name made lowercase.
    numrest = models.IntegerField(db_column='NUMREST')  # Field name made lowercase.
    numdisp = models.IntegerField(db_column='NUMDISP')  # Field name made lowercase.
    numforcmnt = models.IntegerField(db_column='NUMFORCMNT')  # Field name made lowercase.
    numunfload = models.IntegerField(db_column='NUMUNFLOAD')  # Field name made lowercase.
    numwind = models.IntegerField(db_column='NUMWIND')  # Field name made lowercase.
    numeleoff = models.IntegerField(db_column='NUMELEOFF')  # Field name made lowercase.
    numallow = models.IntegerField(db_column='NUMALLOW')  # Field name made lowercase.
    numisect = models.IntegerField(db_column='NUMISECT')  # Field name made lowercase.
    numflange = models.IntegerField(db_column='NUMFLANGE')  # Field name made lowercase.
    version = models.TextField(db_column='VERSION', blank=True, null=True)  # Field name made lowercase.
    vert_i = models.FloatField(db_column='VERT_I')  # Field name made lowercase.
    vert_j = models.FloatField(db_column='VERT_J')  # Field name made lowercase.
    vert_k = models.FloatField(db_column='VERT_K')  # Field name made lowercase.
    north_x = models.FloatField(db_column='NORTH_X')  # Field name made lowercase.
    north_y = models.FloatField(db_column='NORTH_Y')  # Field name made lowercase.
    north_z = models.FloatField(db_column='NORTH_Z')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_CONTROL'


class InputDisplmnt(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    disp_ptr = models.IntegerField(db_column='DISP_PTR')  # Field name made lowercase.
    disp_num = models.IntegerField(db_column='DISP_NUM')  # Field name made lowercase.
    node_num = models.IntegerField(db_column='NODE_NUM')  # Field name made lowercase.
    vector_num = models.IntegerField(db_column='VECTOR_NUM')  # Field name made lowercase.
    rx = models.FloatField(db_column='RX')  # Field name made lowercase.
    ry = models.FloatField(db_column='RY')  # Field name made lowercase.
    rz = models.FloatField(db_column='RZ')  # Field name made lowercase.
    dx = models.FloatField(db_column='DX')  # Field name made lowercase.
    dy = models.FloatField(db_column='DY')  # Field name made lowercase.
    dz = models.FloatField(db_column='DZ')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_DISPLMNT'


class InputEquipment(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    eqp_ptr = models.IntegerField(db_column='EQP_PTR')  # Field name made lowercase.
    node1 = models.IntegerField(db_column='NODE1')  # Field name made lowercase.
    cosx1 = models.FloatField(db_column='COSX1')  # Field name made lowercase.
    cosy1 = models.FloatField(db_column='COSY1')  # Field name made lowercase.
    cosz1 = models.FloatField(db_column='COSZ1')  # Field name made lowercase.
    rating1 = models.FloatField(db_column='RATING1')  # Field name made lowercase.
    method1 = models.IntegerField(db_column='METHOD1')  # Field name made lowercase.
    node2 = models.IntegerField(db_column='NODE2')  # Field name made lowercase.
    cosx2 = models.FloatField(db_column='COSX2')  # Field name made lowercase.
    cosy2 = models.FloatField(db_column='COSY2')  # Field name made lowercase.
    cosz2 = models.FloatField(db_column='COSZ2')  # Field name made lowercase.
    rating2 = models.FloatField(db_column='RATING2')  # Field name made lowercase.
    method2 = models.IntegerField(db_column='METHOD2')  # Field name made lowercase.
    fx1 = models.FloatField(db_column='FX1')  # Field name made lowercase.
    fx2 = models.FloatField(db_column='FX2')  # Field name made lowercase.
    fy1 = models.FloatField(db_column='FY1')  # Field name made lowercase.
    fy2 = models.FloatField(db_column='FY2')  # Field name made lowercase.
    fz1 = models.FloatField(db_column='FZ1')  # Field name made lowercase.
    fz2 = models.FloatField(db_column='FZ2')  # Field name made lowercase.
    mx1 = models.FloatField(db_column='MX1')  # Field name made lowercase.
    mx2 = models.FloatField(db_column='MX2')  # Field name made lowercase.
    my1 = models.FloatField(db_column='MY1')  # Field name made lowercase.
    my2 = models.FloatField(db_column='MY2')  # Field name made lowercase.
    mz1 = models.FloatField(db_column='MZ1')  # Field name made lowercase.
    mz2 = models.FloatField(db_column='MZ2')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_EQUIPMENT'


class InputExpjt(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    expjt_ptr = models.IntegerField(db_column='EXPJT_PTR')  # Field name made lowercase.
    axial_stif = models.FloatField(db_column='AXIAL_STIF')  # Field name made lowercase.
    bel_dia = models.FloatField(db_column='BEL_DIA')  # Field name made lowercase.
    bend_stif = models.FloatField(db_column='BEND_STIF')  # Field name made lowercase.
    tors_stif = models.FloatField(db_column='TORS_STIF')  # Field name made lowercase.
    trans_stif = models.FloatField(db_column='TRANS_STIF')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_EXPJT'


class InputFlanges(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    flg_ptr = models.IntegerField(db_column='FLG_PTR')  # Field name made lowercase.
    flange_location = models.TextField(db_column='FLANGE_LOCATION', blank=True, null=True)  # Field name made lowercase.
    method = models.TextField(db_column='METHOD', blank=True, null=True)  # Field name made lowercase.
    class_grade = models.TextField(db_column='CLASS_GRADE', blank=True, null=True)  # Field name made lowercase.
    bolt_area = models.FloatField(db_column='BOLT_AREA')  # Field name made lowercase.
    bolt_circle_dia = models.FloatField(db_column='BOLT_CIRCLE_DIA')  # Field name made lowercase.
    gasket_diameter = models.FloatField(db_column='GASKET_DIAMETER')  # Field name made lowercase.
    pressure1 = models.FloatField(db_column='PRESSURE1')  # Field name made lowercase.
    pressure10 = models.FloatField(db_column='PRESSURE10')  # Field name made lowercase.
    pressure11 = models.FloatField(db_column='PRESSURE11')  # Field name made lowercase.
    pressure12 = models.FloatField(db_column='PRESSURE12')  # Field name made lowercase.
    pressure13 = models.FloatField(db_column='PRESSURE13')  # Field name made lowercase.
    pressure14 = models.FloatField(db_column='PRESSURE14')  # Field name made lowercase.
    pressure15 = models.FloatField(db_column='PRESSURE15')  # Field name made lowercase.
    pressure16 = models.FloatField(db_column='PRESSURE16')  # Field name made lowercase.
    pressure17 = models.FloatField(db_column='PRESSURE17')  # Field name made lowercase.
    pressure18 = models.FloatField(db_column='PRESSURE18')  # Field name made lowercase.
    pressure19 = models.FloatField(db_column='PRESSURE19')  # Field name made lowercase.
    pressure2 = models.FloatField(db_column='PRESSURE2')  # Field name made lowercase.
    pressure20 = models.FloatField(db_column='PRESSURE20')  # Field name made lowercase.
    pressure21 = models.FloatField(db_column='PRESSURE21')  # Field name made lowercase.
    pressure22 = models.FloatField(db_column='PRESSURE22')  # Field name made lowercase.
    pressure23 = models.FloatField(db_column='PRESSURE23')  # Field name made lowercase.
    pressure24 = models.FloatField(db_column='PRESSURE24')  # Field name made lowercase.
    pressure3 = models.FloatField(db_column='PRESSURE3')  # Field name made lowercase.
    pressure4 = models.FloatField(db_column='PRESSURE4')  # Field name made lowercase.
    pressure5 = models.FloatField(db_column='PRESSURE5')  # Field name made lowercase.
    pressure6 = models.FloatField(db_column='PRESSURE6')  # Field name made lowercase.
    pressure7 = models.FloatField(db_column='PRESSURE7')  # Field name made lowercase.
    pressure8 = models.FloatField(db_column='PRESSURE8')  # Field name made lowercase.
    pressure9 = models.FloatField(db_column='PRESSURE9')  # Field name made lowercase.
    sy1 = models.FloatField(db_column='SY1')  # Field name made lowercase.
    sy2 = models.FloatField(db_column='SY2')  # Field name made lowercase.
    sy3 = models.FloatField(db_column='SY3')  # Field name made lowercase.
    sy4 = models.FloatField(db_column='SY4')  # Field name made lowercase.
    sy5 = models.FloatField(db_column='SY5')  # Field name made lowercase.
    sy6 = models.FloatField(db_column='SY6')  # Field name made lowercase.
    sy7 = models.FloatField(db_column='SY7')  # Field name made lowercase.
    sy8 = models.FloatField(db_column='SY8')  # Field name made lowercase.
    sy9 = models.FloatField(db_column='SY9')  # Field name made lowercase.
    sy_cold = models.FloatField(db_column='SY_COLD')  # Field name made lowercase.
    temperature1 = models.FloatField(db_column='TEMPERATURE1')  # Field name made lowercase.
    temperature10 = models.FloatField(db_column='TEMPERATURE10')  # Field name made lowercase.
    temperature11 = models.FloatField(db_column='TEMPERATURE11')  # Field name made lowercase.
    temperature12 = models.FloatField(db_column='TEMPERATURE12')  # Field name made lowercase.
    temperature13 = models.FloatField(db_column='TEMPERATURE13')  # Field name made lowercase.
    temperature14 = models.FloatField(db_column='TEMPERATURE14')  # Field name made lowercase.
    temperature15 = models.FloatField(db_column='TEMPERATURE15')  # Field name made lowercase.
    temperature16 = models.FloatField(db_column='TEMPERATURE16')  # Field name made lowercase.
    temperature17 = models.FloatField(db_column='TEMPERATURE17')  # Field name made lowercase.
    temperature18 = models.FloatField(db_column='TEMPERATURE18')  # Field name made lowercase.
    temperature19 = models.FloatField(db_column='TEMPERATURE19')  # Field name made lowercase.
    temperature2 = models.FloatField(db_column='TEMPERATURE2')  # Field name made lowercase.
    temperature20 = models.FloatField(db_column='TEMPERATURE20')  # Field name made lowercase.
    temperature21 = models.FloatField(db_column='TEMPERATURE21')  # Field name made lowercase.
    temperature22 = models.FloatField(db_column='TEMPERATURE22')  # Field name made lowercase.
    temperature23 = models.FloatField(db_column='TEMPERATURE23')  # Field name made lowercase.
    temperature24 = models.FloatField(db_column='TEMPERATURE24')  # Field name made lowercase.
    temperature3 = models.FloatField(db_column='TEMPERATURE3')  # Field name made lowercase.
    temperature4 = models.FloatField(db_column='TEMPERATURE4')  # Field name made lowercase.
    temperature5 = models.FloatField(db_column='TEMPERATURE5')  # Field name made lowercase.
    temperature6 = models.FloatField(db_column='TEMPERATURE6')  # Field name made lowercase.
    temperature7 = models.FloatField(db_column='TEMPERATURE7')  # Field name made lowercase.
    temperature8 = models.FloatField(db_column='TEMPERATURE8')  # Field name made lowercase.
    temperature9 = models.FloatField(db_column='TEMPERATURE9')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_FLANGES'


class InputForcmnt(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    forcmnt_ptr = models.IntegerField(db_column='FORCMNT_PTR')  # Field name made lowercase.
    forcmnt_num = models.IntegerField(db_column='FORCMNT_NUM')  # Field name made lowercase.
    node_num = models.IntegerField(db_column='NODE_NUM')  # Field name made lowercase.
    vector_num = models.IntegerField(db_column='VECTOR_NUM')  # Field name made lowercase.
    fx = models.FloatField(db_column='FX')  # Field name made lowercase.
    fy = models.FloatField(db_column='FY')  # Field name made lowercase.
    fz = models.FloatField(db_column='FZ')  # Field name made lowercase.
    mx = models.FloatField(db_column='MX')  # Field name made lowercase.
    my = models.FloatField(db_column='MY')  # Field name made lowercase.
    mz = models.FloatField(db_column='MZ')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_FORCMNT'


class InputHangers(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    hanger_ptr = models.IntegerField(db_column='HANGER_PTR')  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    cnode = models.IntegerField(db_column='CNODE')  # Field name made lowercase.
    freeanchor1 = models.FloatField(db_column='FREEANCHOR1')  # Field name made lowercase.
    freeanchor2 = models.FloatField(db_column='FREEANCHOR2')  # Field name made lowercase.
    doftype1 = models.FloatField(db_column='DOFTYPE1')  # Field name made lowercase.
    doftype2 = models.FloatField(db_column='DOFTYPE2')  # Field name made lowercase.
    hgr_tag = models.TextField(db_column='HGR_TAG', blank=True, null=True)  # Field name made lowercase.
    hgr_guid = models.TextField(db_column='HGR_GUID', blank=True, null=True)  # Field name made lowercase.
    avail_space = models.FloatField(db_column='AVAIL_SPACE')  # Field name made lowercase.
    cold_load = models.FloatField(db_column='COLD_LOAD')  # Field name made lowercase.
    const_eff_load = models.FloatField(db_column='CONST_EFF_LOAD')  # Field name made lowercase.
    hgr_table = models.FloatField(db_column='HGR_TABLE')  # Field name made lowercase.
    hot_load = models.FloatField(db_column='HOT_LOAD')  # Field name made lowercase.
    load_var = models.FloatField(db_column='LOAD_VAR')  # Field name made lowercase.
    max_travel = models.FloatField(db_column='MAX_TRAVEL')  # Field name made lowercase.
    multi_lc = models.FloatField(db_column='MULTI_LC')  # Field name made lowercase.
    num_hgr = models.FloatField(db_column='NUM_HGR')  # Field name made lowercase.
    rigid_sup = models.FloatField(db_column='RIGID_SUP')  # Field name made lowercase.
    short_range = models.FloatField(db_column='SHORT_RANGE')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_HANGERS'


class InputNodalCoordinates(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    from_node_x = models.FloatField(db_column='FROM_NODE_X')  # Field name made lowercase.
    from_node_y = models.FloatField(db_column='FROM_NODE_Y')  # Field name made lowercase.
    from_node_z = models.FloatField(db_column='FROM_NODE_Z')  # Field name made lowercase.
    to_node_x = models.FloatField(db_column='TO_NODE_X')  # Field name made lowercase.
    to_node_y = models.FloatField(db_column='TO_NODE_Y')  # Field name made lowercase.
    to_node_z = models.FloatField(db_column='TO_NODE_Z')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_NODAL_COORDINATES'


class InputNozzlesApi650(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    tank_node = models.IntegerField(db_column='TANK_NODE')  # Field name made lowercase.
    nozzle_node = models.IntegerField(db_column='NOZZLE_NODE')  # Field name made lowercase.
    deltat = models.FloatField(db_column='DELTAT')  # Field name made lowercase.
    emod = models.FloatField(db_column='EMOD')  # Field name made lowercase.
    fluid_height = models.FloatField(db_column='FLUID_HEIGHT')  # Field name made lowercase.
    fluid_sg = models.FloatField(db_column='FLUID_SG')  # Field name made lowercase.
    noz_height = models.FloatField(db_column='NOZ_HEIGHT')  # Field name made lowercase.
    noz_od = models.FloatField(db_column='NOZ_OD')  # Field name made lowercase.
    noz_wt = models.FloatField(db_column='NOZ_WT')  # Field name made lowercase.
    reinforce = models.FloatField(db_column='REINFORCE')  # Field name made lowercase.
    tank_od = models.FloatField(db_column='TANK_OD')  # Field name made lowercase.
    tank_wt = models.FloatField(db_column='TANK_WT')  # Field name made lowercase.
    therm_exp_coeff = models.FloatField(db_column='THERM_EXP_COEFF')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_NOZZLES_API650'


class InputNozzlesCustom(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    vessel_node = models.IntegerField(db_column='VESSEL_NODE')  # Field name made lowercase.
    nozzle_node = models.IntegerField(db_column='NOZZLE_NODE')  # Field name made lowercase.
    ves_cent_x = models.FloatField(db_column='VES_CENT_X')  # Field name made lowercase.
    ves_cent_y = models.FloatField(db_column='VES_CENT_Y')  # Field name made lowercase.
    ves_cent_z = models.FloatField(db_column='VES_CENT_Z')  # Field name made lowercase.
    ves_mat = models.FloatField(db_column='VES_MAT')  # Field name made lowercase.
    material_name = models.TextField(db_column='MATERIAL_NAME', blank=True, null=True)  # Field name made lowercase.
    axial_tran_stiff = models.FloatField(db_column='AXIAL_TRAN_STIFF')  # Field name made lowercase.
    in_plane_bend_stiff = models.FloatField(db_column='IN_PLANE_BEND_STIFF')  # Field name made lowercase.
    noz_od = models.FloatField(db_column='NOZ_OD')  # Field name made lowercase.
    noz_wt = models.FloatField(db_column='NOZ_WT')  # Field name made lowercase.
    out_plane_bend_stiff = models.FloatField(db_column='OUT_PLANE_BEND_STIFF')  # Field name made lowercase.
    torsional_bend_stiff = models.FloatField(db_column='TORSIONAL_BEND_STIFF')  # Field name made lowercase.
    ves_od = models.FloatField(db_column='VES_OD')  # Field name made lowercase.
    ves_rpt = models.FloatField(db_column='VES_RPT')  # Field name made lowercase.
    ves_wt = models.FloatField(db_column='VES_WT')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_NOZZLES_CUSTOM'


class InputNozzlesPd5500(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    vessel_node = models.IntegerField(db_column='VESSEL_NODE')  # Field name made lowercase.
    nozzle_node = models.IntegerField(db_column='NOZZLE_NODE')  # Field name made lowercase.
    vessel_type = models.IntegerField(db_column='VESSEL_TYPE')  # Field name made lowercase.
    ves_cent_x = models.FloatField(db_column='VES_CENT_X')  # Field name made lowercase.
    ves_cent_y = models.FloatField(db_column='VES_CENT_Y')  # Field name made lowercase.
    ves_cent_z = models.FloatField(db_column='VES_CENT_Z')  # Field name made lowercase.
    ves_mat = models.FloatField(db_column='VES_MAT')  # Field name made lowercase.
    material_name = models.TextField(db_column='MATERIAL_NAME', blank=True, null=True)  # Field name made lowercase.
    dist_head = models.FloatField(db_column='DIST_HEAD')  # Field name made lowercase.
    dist_opp_head = models.FloatField(db_column='DIST_OPP_HEAD')  # Field name made lowercase.
    noz_od = models.FloatField(db_column='NOZ_OD')  # Field name made lowercase.
    ves_od = models.FloatField(db_column='VES_OD')  # Field name made lowercase.
    ves_rpt = models.FloatField(db_column='VES_RPT')  # Field name made lowercase.
    ves_temp = models.FloatField(db_column='VES_TEMP')  # Field name made lowercase.
    ves_wt = models.FloatField(db_column='VES_WT')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_NOZZLES_PD5500'


class InputNozzlesWrc297(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    vessel_node = models.IntegerField(db_column='VESSEL_NODE')  # Field name made lowercase.
    nozzle_node = models.IntegerField(db_column='NOZZLE_NODE')  # Field name made lowercase.
    ves_cent_x = models.FloatField(db_column='VES_CENT_X')  # Field name made lowercase.
    ves_cent_y = models.FloatField(db_column='VES_CENT_Y')  # Field name made lowercase.
    ves_cent_z = models.FloatField(db_column='VES_CENT_Z')  # Field name made lowercase.
    ves_mat = models.FloatField(db_column='VES_MAT')  # Field name made lowercase.
    material_name = models.TextField(db_column='MATERIAL_NAME', blank=True, null=True)  # Field name made lowercase.
    dist_head = models.FloatField(db_column='DIST_HEAD')  # Field name made lowercase.
    dist_opp_head = models.FloatField(db_column='DIST_OPP_HEAD')  # Field name made lowercase.
    noz_od = models.FloatField(db_column='NOZ_OD')  # Field name made lowercase.
    noz_wt = models.FloatField(db_column='NOZ_WT')  # Field name made lowercase.
    ves_od = models.FloatField(db_column='VES_OD')  # Field name made lowercase.
    ves_rpt = models.FloatField(db_column='VES_RPT')  # Field name made lowercase.
    ves_temp = models.FloatField(db_column='VES_TEMP')  # Field name made lowercase.
    ves_wt = models.FloatField(db_column='VES_WT')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_NOZZLES_WRC297'


class InputOffsets(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    offsets_ptr = models.IntegerField(db_column='OFFSETS_PTR')  # Field name made lowercase.
    fromx = models.FloatField(db_column='FROMX')  # Field name made lowercase.
    fromy = models.FloatField(db_column='FROMY')  # Field name made lowercase.
    fromz = models.FloatField(db_column='FROMZ')  # Field name made lowercase.
    tox = models.FloatField(db_column='TOX')  # Field name made lowercase.
    toy = models.FloatField(db_column='TOY')  # Field name made lowercase.
    toz = models.FloatField(db_column='TOZ')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_OFFSETS'


class InputReducers(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    red_ptr = models.IntegerField(db_column='RED_PTR')  # Field name made lowercase.
    alpha = models.FloatField(db_column='ALPHA')  # Field name made lowercase.
    diameter2 = models.FloatField(db_column='DIAMETER2')  # Field name made lowercase.
    r1 = models.FloatField(db_column='R1')  # Field name made lowercase.
    r2 = models.FloatField(db_column='R2')  # Field name made lowercase.
    thickness2 = models.FloatField(db_column='THICKNESS2')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_REDUCERS'


class InputRestraints(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    rest_ptr = models.IntegerField(db_column='REST_PTR')  # Field name made lowercase.
    node_num = models.IntegerField(db_column='NODE_NUM')  # Field name made lowercase.
    node_name = models.TextField(db_column='NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    res_typeid = models.IntegerField(db_column='RES_TYPEID')  # Field name made lowercase.
    xcosine = models.FloatField(db_column='XCOSINE')  # Field name made lowercase.
    ycosine = models.FloatField(db_column='YCOSINE')  # Field name made lowercase.
    zcosine = models.FloatField(db_column='ZCOSINE')  # Field name made lowercase.
    res_tag = models.TextField(db_column='RES_TAG', blank=True, null=True)  # Field name made lowercase.
    res_guid = models.TextField(db_column='RES_GUID', blank=True, null=True)  # Field name made lowercase.
    cnode = models.FloatField(db_column='CNODE')  # Field name made lowercase.
    fric_coef = models.FloatField(db_column='FRIC_COEF')  # Field name made lowercase.
    gap = models.FloatField(db_column='GAP')  # Field name made lowercase.
    stiffness = models.FloatField(db_column='STIFFNESS')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_RESTRAINTS'


class InputRigids(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    rigid_ptr = models.IntegerField(db_column='RIGID_PTR')  # Field name made lowercase.
    rigid_type = models.TextField(db_column='RIGID_TYPE', blank=True, null=True)  # Field name made lowercase.
    rigid_wgt = models.FloatField(db_column='RIGID_WGT')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_RIGIDS'


class InputSiftees(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    sif_ptr = models.IntegerField(db_column='SIF_PTR')  # Field name made lowercase.
    sif_num = models.IntegerField(db_column='SIF_NUM')  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    type = models.IntegerField(db_column='TYPE')  # Field name made lowercase.
    b1 = models.FloatField(db_column='B1')  # Field name made lowercase.
    b2 = models.FloatField(db_column='B2')  # Field name made lowercase.
    crotch = models.FloatField(db_column='CROTCH')  # Field name made lowercase.
    fillet = models.FloatField(db_column='FILLET')  # Field name made lowercase.
    ftg_ro = models.FloatField(db_column='FTG_RO')  # Field name made lowercase.
    pad_thk = models.FloatField(db_column='PAD_THK')  # Field name made lowercase.
    sif_axial = models.FloatField(db_column='SIF_AXIAL')  # Field name made lowercase.
    sif_in = models.FloatField(db_column='SIF_IN')  # Field name made lowercase.
    sif_out = models.FloatField(db_column='SIF_OUT')  # Field name made lowercase.
    sif_pressure = models.FloatField(db_column='SIF_PRESSURE')  # Field name made lowercase.
    sif_torsion = models.FloatField(db_column='SIF_TORSION')  # Field name made lowercase.
    stressindex_ia = models.FloatField(db_column='STRESSINDEX_Ia')  # Field name made lowercase.
    stressindex_iin = models.FloatField(db_column='STRESSINDEX_Iin')  # Field name made lowercase.
    stressindex_iout = models.FloatField(db_column='STRESSINDEX_Iout')  # Field name made lowercase.
    stressindex_ipr = models.FloatField(db_column='STRESSINDEX_Ipr')  # Field name made lowercase.
    stressindex_it = models.FloatField(db_column='STRESSINDEX_It')  # Field name made lowercase.
    weld_id = models.FloatField(db_column='WELD_ID')  # Field name made lowercase.
    weld_d = models.FloatField(db_column='WELD_d')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_SIFTEES'


class InputTitle(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    title = models.TextField(db_column='TITLE', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_TITLE'


class InputUniform(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    unif_ptr = models.IntegerField(db_column='UNIF_PTR')  # Field name made lowercase.
    vector_num = models.IntegerField(db_column='VECTOR_NUM')  # Field name made lowercase.
    utype = models.IntegerField(db_column='UTYPE')  # Field name made lowercase.
    ux = models.FloatField(db_column='UX')  # Field name made lowercase.
    uy = models.FloatField(db_column='UY')  # Field name made lowercase.
    uz = models.FloatField(db_column='UZ')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_UNIFORM'


class InputUnits(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    length = models.TextField(db_column='LENGTH', blank=True, null=True)  # Field name made lowercase.
    force = models.TextField(db_column='FORCE', blank=True, null=True)  # Field name made lowercase.
    mass_dyn = models.TextField(db_column='MASS_DYN', blank=True, null=True)  # Field name made lowercase.
    moment_in = models.TextField(db_column='MOMENT_IN', blank=True, null=True)  # Field name made lowercase.
    moment_out = models.TextField(db_column='MOMENT_OUT', blank=True, null=True)  # Field name made lowercase.
    stress = models.TextField(db_column='STRESS', blank=True, null=True)  # Field name made lowercase.
    temp = models.TextField(db_column='TEMP', blank=True, null=True)  # Field name made lowercase.
    pressure = models.TextField(db_column='PRESSURE', blank=True, null=True)  # Field name made lowercase.
    emodulus = models.TextField(db_column='EMODULUS', blank=True, null=True)  # Field name made lowercase.
    pipe_density = models.TextField(db_column='PIPE_DENSITY', blank=True, null=True)  # Field name made lowercase.
    insul_density = models.TextField(db_column='INSUL_DENSITY', blank=True, null=True)  # Field name made lowercase.
    fluid_density = models.TextField(db_column='FLUID_DENSITY', blank=True, null=True)  # Field name made lowercase.
    trans = models.TextField(db_column='TRANS', blank=True, null=True)  # Field name made lowercase.
    rot_stiff = models.TextField(db_column='ROT_STIFF', blank=True, null=True)  # Field name made lowercase.
    unif_load = models.TextField(db_column='UNIF_LOAD', blank=True, null=True)  # Field name made lowercase.
    gload = models.TextField(db_column='GLOAD', blank=True, null=True)  # Field name made lowercase.
    wind_load = models.TextField(db_column='WIND_LOAD', blank=True, null=True)  # Field name made lowercase.
    elevation = models.TextField(db_column='ELEVATION', blank=True, null=True)  # Field name made lowercase.
    comp_len = models.TextField(db_column='COMP_LEN', blank=True, null=True)  # Field name made lowercase.
    diameter = models.TextField(db_column='DIAMETER', blank=True, null=True)  # Field name made lowercase.
    thickness = models.TextField(db_column='THICKNESS', blank=True, null=True)  # Field name made lowercase.
    clength = models.FloatField(db_column='CLENGTH')  # Field name made lowercase.
    cforce = models.FloatField(db_column='CFORCE')  # Field name made lowercase.
    cmass_dyn = models.FloatField(db_column='CMASS_DYN')  # Field name made lowercase.
    cmoment_in = models.FloatField(db_column='CMOMENT_IN')  # Field name made lowercase.
    cmoment_out = models.FloatField(db_column='CMOMENT_OUT')  # Field name made lowercase.
    cstress = models.FloatField(db_column='CSTRESS')  # Field name made lowercase.
    ctemp = models.FloatField(db_column='CTEMP')  # Field name made lowercase.
    cpressure = models.FloatField(db_column='CPRESSURE')  # Field name made lowercase.
    cemod = models.FloatField(db_column='CEMOD')  # Field name made lowercase.
    cpdens = models.FloatField(db_column='CPDENS')  # Field name made lowercase.
    cidens = models.FloatField(db_column='CIDENS')  # Field name made lowercase.
    cfdens = models.FloatField(db_column='CFDENS')  # Field name made lowercase.
    ctrans = models.FloatField(db_column='CTRANS')  # Field name made lowercase.
    crotstiff = models.FloatField(db_column='CROTSTIFF')  # Field name made lowercase.
    cunifload = models.FloatField(db_column='CUNIFLOAD')  # Field name made lowercase.
    cgload = models.FloatField(db_column='CGLOAD')  # Field name made lowercase.
    cwload = models.FloatField(db_column='CWLOAD')  # Field name made lowercase.
    celevation = models.FloatField(db_column='CELEVATION')  # Field name made lowercase.
    ccomplen = models.FloatField(db_column='CCOMPLEN')  # Field name made lowercase.
    cdiameter = models.FloatField(db_column='CDIAMETER')  # Field name made lowercase.
    cthickness = models.FloatField(db_column='CTHICKNESS')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_UNITS'


class InputUserNodalCoordinates(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    node_x = models.FloatField(db_column='NODE_X')  # Field name made lowercase.
    node_y = models.FloatField(db_column='NODE_Y')  # Field name made lowercase.
    node_z = models.FloatField(db_column='NODE_Z')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_USER_NODAL_COORDINATES'


class InputWind(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    wind_ptr = models.IntegerField(db_column='WIND_PTR')  # Field name made lowercase.
    entry_type = models.FloatField(db_column='ENTRY_TYPE')  # Field name made lowercase.
    wadd_mass = models.FloatField(db_column='WADD_MASS')  # Field name made lowercase.
    wlift_coeff = models.FloatField(db_column='WLIFT_COEFF')  # Field name made lowercase.
    wmar_growth = models.FloatField(db_column='WMAR_GROWTH')  # Field name made lowercase.
    wmar_growth_density = models.FloatField(db_column='WMAR_GROWTH_DENSITY')  # Field name made lowercase.
    wshap_wdrc = models.FloatField(db_column='WSHAP_WDRC')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'INPUT_WIND'


class Infoimports(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    os = models.TextField(db_column='OS', blank=True, null=True)  # Field name made lowercase.
    sistema = models.TextField(db_column='Sistema', blank=True, null=True)  # Field name made lowercase.
    revisão = models.TextField(db_column='Revisão', blank=True, null=True)  # Field name made lowercase.
    dataenvio = models.DateTimeField(db_column='DataEnvio', blank=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'InfoImports'


class OutputComponentStresses(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    piping_code = models.TextField(db_column='PIPING_CODE', blank=True, null=True)  # Field name made lowercase.
    check_status = models.TextField(db_column='CHECK_STATUS', blank=True, null=True)  # Field name made lowercase.
    stress_units = models.TextField(db_column='STRESS_UNITS', blank=True, null=True)  # Field name made lowercase.
    allow_stressf = models.FloatField(db_column='ALLOW_STRESSF')  # Field name made lowercase.
    bending_stressf = models.FloatField(db_column='BENDING_STRESSF')  # Field name made lowercase.
    code_stressf = models.FloatField(db_column='CODE_STRESSF')  # Field name made lowercase.
    ratiof = models.FloatField(db_column='RATIOF')  # Field name made lowercase.
    sifinf = models.FloatField(db_column='SIFINF')  # Field name made lowercase.
    sifoutf = models.FloatField(db_column='SIFOUTF')  # Field name made lowercase.
    torsion_stressf = models.FloatField(db_column='TORSION_STRESSF')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_COMPONENT_STRESSES'


class OutputDisplacements(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    dx = models.FloatField(db_column='DX')  # Field name made lowercase.
    dy = models.FloatField(db_column='DY')  # Field name made lowercase.
    dz = models.FloatField(db_column='DZ')  # Field name made lowercase.
    dunits = models.TextField(db_column='DUNITS', blank=True, null=True)  # Field name made lowercase.
    rx = models.FloatField(db_column='RX')  # Field name made lowercase.
    ry = models.FloatField(db_column='RY')  # Field name made lowercase.
    rz = models.FloatField(db_column='RZ')  # Field name made lowercase.
    runits = models.TextField(db_column='RUNITS', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_DISPLACEMENTS'


class OutputDnvComponent(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    check_status = models.TextField(db_column='CHECK_STATUS', blank=True, null=True)  # Field name made lowercase.
    u_operationf = models.FloatField(db_column='U_OPERATIONF')  # Field name made lowercase.
    u_systestf = models.FloatField(db_column='U_SYSTESTF')  # Field name made lowercase.
    u_collapsef = models.FloatField(db_column='U_COLLAPSEF')  # Field name made lowercase.
    u_buckf = models.FloatField(db_column='U_BUCKF')  # Field name made lowercase.
    u_lccaf = models.FloatField(db_column='U_LCCAF')  # Field name made lowercase.
    u_lccbf = models.FloatField(db_column='U_LCCBF')  # Field name made lowercase.
    u_dccaf = models.FloatField(db_column='U_DCCAF')  # Field name made lowercase.
    u_dccbf = models.FloatField(db_column='U_DCCBF')  # Field name made lowercase.
    t_operationf = models.FloatField(db_column='T_OPERATIONF')  # Field name made lowercase.
    t_systestf = models.FloatField(db_column='T_SYSTESTF')  # Field name made lowercase.
    t_collapsef = models.FloatField(db_column='T_COLLAPSEF')  # Field name made lowercase.
    t_buckf = models.FloatField(db_column='T_BUCKF')  # Field name made lowercase.
    t_lccaf = models.FloatField(db_column='T_LCCAF')  # Field name made lowercase.
    t_lccbf = models.FloatField(db_column='T_LCCBF')  # Field name made lowercase.
    t_dccaf = models.FloatField(db_column='T_DCCAF')  # Field name made lowercase.
    t_dccbf = models.FloatField(db_column='T_DCCBF')  # Field name made lowercase.
    wallthickf = models.FloatField(db_column='WALLTHICKF')  # Field name made lowercase.
    warningf = models.TextField(db_column='WARNINGF', blank=True, null=True)  # Field name made lowercase.
    depthf = models.FloatField(db_column='DEPTHF')  # Field name made lowercase.
    pextf = models.FloatField(db_column='PEXTF')  # Field name made lowercase.
    pint1f = models.FloatField(db_column='PINT1F')  # Field name made lowercase.
    pint2f = models.FloatField(db_column='PINT2F')  # Field name made lowercase.
    faxlforcef = models.FloatField(db_column='FAXLFORCEF')  # Field name made lowercase.
    eaxlforcef = models.FloatField(db_column='EAXLFORCEF')  # Field name made lowercase.
    fmomentf = models.FloatField(db_column='FMOMENTF')  # Field name made lowercase.
    emomentf = models.FloatField(db_column='EMOMENTF')  # Field name made lowercase.
    fstrainf = models.FloatField(db_column='FSTRAINF')  # Field name made lowercase.
    estrainf = models.FloatField(db_column='ESTRAINF')  # Field name made lowercase.
    thick_units = models.TextField(db_column='THICK_UNITS', blank=True, null=True)  # Field name made lowercase.
    elevation_units = models.TextField(db_column='ELEVATION_UNITS', blank=True, null=True)  # Field name made lowercase.
    pressure_units = models.TextField(db_column='PRESSURE_UNITS', blank=True, null=True)  # Field name made lowercase.
    force_units = models.TextField(db_column='FORCE_UNITS', blank=True, null=True)  # Field name made lowercase.
    moment_units = models.TextField(db_column='MOMENT_UNITS', blank=True, null=True)  # Field name made lowercase.
    u_operationt = models.FloatField(db_column='U_OPERATIONT')  # Field name made lowercase.
    u_systestt = models.FloatField(db_column='U_SYSTESTT')  # Field name made lowercase.
    u_collapset = models.FloatField(db_column='U_COLLAPSET')  # Field name made lowercase.
    u_buckt = models.FloatField(db_column='U_BUCKT')  # Field name made lowercase.
    u_lccat = models.FloatField(db_column='U_LCCAT')  # Field name made lowercase.
    u_lccbt = models.FloatField(db_column='U_LCCBT')  # Field name made lowercase.
    u_dccat = models.FloatField(db_column='U_DCCAT')  # Field name made lowercase.
    u_dccbt = models.FloatField(db_column='U_DCCBT')  # Field name made lowercase.
    t_operationt = models.FloatField(db_column='T_OPERATIONT')  # Field name made lowercase.
    t_systestt = models.FloatField(db_column='T_SYSTESTT')  # Field name made lowercase.
    t_collapset = models.FloatField(db_column='T_COLLAPSET')  # Field name made lowercase.
    t_buckt = models.FloatField(db_column='T_BUCKT')  # Field name made lowercase.
    t_lccat = models.FloatField(db_column='T_LCCAT')  # Field name made lowercase.
    t_lccbt = models.FloatField(db_column='T_LCCBT')  # Field name made lowercase.
    t_dccat = models.FloatField(db_column='T_DCCAT')  # Field name made lowercase.
    t_dccbt = models.FloatField(db_column='T_DCCBT')  # Field name made lowercase.
    wallthickt = models.FloatField(db_column='WALLTHICKT')  # Field name made lowercase.
    warningt = models.TextField(db_column='WARNINGT', blank=True, null=True)  # Field name made lowercase.
    deptht = models.FloatField(db_column='DEPTHT')  # Field name made lowercase.
    pextt = models.FloatField(db_column='PEXTT')  # Field name made lowercase.
    pint1t = models.FloatField(db_column='PINT1T')  # Field name made lowercase.
    pint2t = models.FloatField(db_column='PINT2T')  # Field name made lowercase.
    faxlforcet = models.FloatField(db_column='FAXLFORCET')  # Field name made lowercase.
    eaxlforcet = models.FloatField(db_column='EAXLFORCET')  # Field name made lowercase.
    fmomentt = models.FloatField(db_column='FMOMENTT')  # Field name made lowercase.
    emomentt = models.FloatField(db_column='EMOMENTT')  # Field name made lowercase.
    fstraint = models.FloatField(db_column='FSTRAINT')  # Field name made lowercase.
    estraint = models.FloatField(db_column='ESTRAINT')  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_DNV_COMPONENT'


class OutputEquipment(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    method = models.IntegerField(db_column='METHOD')  # Field name made lowercase.
    fx_limit = models.FloatField(db_column='FX_LIMIT')  # Field name made lowercase.
    fy_limit = models.FloatField(db_column='FY_LIMIT')  # Field name made lowercase.
    fz_limit = models.FloatField(db_column='FZ_LIMIT')  # Field name made lowercase.
    mx_limit = models.FloatField(db_column='MX_LIMIT')  # Field name made lowercase.
    my_limit = models.FloatField(db_column='MY_LIMIT')  # Field name made lowercase.
    mz_limit = models.FloatField(db_column='MZ_LIMIT')  # Field name made lowercase.
    fres_limit = models.FloatField(db_column='FRES_LIMIT')  # Field name made lowercase.
    mres_limit = models.FloatField(db_column='MRES_LIMIT')  # Field name made lowercase.
    passfail = models.FloatField(db_column='PASSFAIL')  # Field name made lowercase.
    fx = models.FloatField(db_column='FX')  # Field name made lowercase.
    fy = models.FloatField(db_column='FY')  # Field name made lowercase.
    fz = models.FloatField(db_column='FZ')  # Field name made lowercase.
    mx = models.FloatField(db_column='MX')  # Field name made lowercase.
    my = models.FloatField(db_column='MY')  # Field name made lowercase.
    mz = models.FloatField(db_column='MZ')  # Field name made lowercase.
    fres = models.FloatField(db_column='FRES')  # Field name made lowercase.
    mres = models.FloatField(db_column='MRES')  # Field name made lowercase.
    fx_per = models.FloatField(db_column='FX_PER')  # Field name made lowercase.
    fy_per = models.FloatField(db_column='FY_PER')  # Field name made lowercase.
    fz_per = models.FloatField(db_column='FZ_PER')  # Field name made lowercase.
    mx_per = models.FloatField(db_column='MX_PER')  # Field name made lowercase.
    my_per = models.FloatField(db_column='MY_PER')  # Field name made lowercase.
    mz_per = models.FloatField(db_column='MZ_PER')  # Field name made lowercase.
    fres_per = models.FloatField(db_column='FRES_PER')  # Field name made lowercase.
    mres_per = models.FloatField(db_column='MRES_PER')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_EQUIPMENT'


class OutputGlobalElementForces(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    axial_forcef = models.FloatField(db_column='AXIAL_FORCEF')  # Field name made lowercase.
    shear_forcef = models.FloatField(db_column='SHEAR_FORCEF')  # Field name made lowercase.
    bending_momentf = models.FloatField(db_column='BENDING_MOMENTF')  # Field name made lowercase.
    torsion_momentf = models.FloatField(db_column='TORSION_MOMENTF')  # Field name made lowercase.
    axial_forcet = models.FloatField(db_column='AXIAL_FORCET')  # Field name made lowercase.
    shear_forcet = models.FloatField(db_column='SHEAR_FORCET')  # Field name made lowercase.
    bending_momentt = models.FloatField(db_column='BENDING_MOMENTT')  # Field name made lowercase.
    torsion_momentt = models.FloatField(db_column='TORSION_MOMENTT')  # Field name made lowercase.
    fxf = models.FloatField(db_column='FXF')  # Field name made lowercase.
    fyf = models.FloatField(db_column='FYF')  # Field name made lowercase.
    fzf = models.FloatField(db_column='FZF')  # Field name made lowercase.
    fxt = models.FloatField(db_column='FXT')  # Field name made lowercase.
    fyt = models.FloatField(db_column='FYT')  # Field name made lowercase.
    fzt = models.FloatField(db_column='FZT')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    mxf = models.FloatField(db_column='MXF')  # Field name made lowercase.
    myf = models.FloatField(db_column='MYF')  # Field name made lowercase.
    mzf = models.FloatField(db_column='MZF')  # Field name made lowercase.
    mxt = models.FloatField(db_column='MXT')  # Field name made lowercase.
    myt = models.FloatField(db_column='MYT')  # Field name made lowercase.
    mzt = models.FloatField(db_column='MZT')  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_GLOBAL_ELEMENT_FORCES'


class OutputHangers(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    numreq = models.IntegerField(db_column='NUMREQ')  # Field name made lowercase.
    fignum = models.TextField(db_column='FIGNUM', blank=True, null=True)  # Field name made lowercase.
    size = models.TextField(db_column='SIZE', blank=True, null=True)  # Field name made lowercase.
    vert_movement = models.FloatField(db_column='VERT_MOVEMENT')  # Field name made lowercase.
    hot_load = models.FloatField(db_column='HOT_LOAD')  # Field name made lowercase.
    th_install_load = models.FloatField(db_column='TH_INSTALL_LOAD')  # Field name made lowercase.
    ac_install_load = models.FloatField(db_column='AC_INSTALL_LOAD')  # Field name made lowercase.
    spring_rate = models.FloatField(db_column='SPRING_RATE')  # Field name made lowercase.
    hor_movement = models.FloatField(db_column='HOR_MOVEMENT')  # Field name made lowercase.
    load_variation = models.FloatField(db_column='LOAD_VARIATION')  # Field name made lowercase.
    manuf = models.TextField(db_column='MANUF', blank=True, null=True)  # Field name made lowercase.
    load_units = models.TextField(db_column='LOAD_UNITS', blank=True, null=True)  # Field name made lowercase.
    movement_units = models.TextField(db_column='MOVEMENT_UNITS', blank=True, null=True)  # Field name made lowercase.
    spring_units = models.TextField(db_column='SPRING_UNITS', blank=True, null=True)  # Field name made lowercase.
    hor_movement_axial = models.FloatField(db_column='HOR_MOVEMENT_AXIAL')  # Field name made lowercase.
    hor_movement_lateral = models.FloatField(db_column='HOR_MOVEMENT_LATERAL')  # Field name made lowercase.
    design_info = models.TextField(db_column='DESIGN_INFO', blank=True, null=True)  # Field name made lowercase.
    hgr_tag = models.TextField(db_column='HGR_TAG', blank=True, null=True)  # Field name made lowercase.
    hgr_guid = models.TextField(db_column='HGR_GUID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_HANGERS'


class OutputLocalElementForces(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    fxf = models.FloatField(db_column='FXF')  # Field name made lowercase.
    fyf = models.FloatField(db_column='FYF')  # Field name made lowercase.
    fzf = models.FloatField(db_column='FZF')  # Field name made lowercase.
    fxt = models.FloatField(db_column='FXT')  # Field name made lowercase.
    fyt = models.FloatField(db_column='FYT')  # Field name made lowercase.
    fzt = models.FloatField(db_column='FZT')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    mxf = models.FloatField(db_column='MXF')  # Field name made lowercase.
    myf = models.FloatField(db_column='MYF')  # Field name made lowercase.
    mzf = models.FloatField(db_column='MZF')  # Field name made lowercase.
    mxt = models.FloatField(db_column='MXT')  # Field name made lowercase.
    myt = models.FloatField(db_column='MYT')  # Field name made lowercase.
    mzt = models.FloatField(db_column='MZT')  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_LOCAL_ELEMENT_FORCES'


class OutputRestraints(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    node_name = models.TextField(db_column='NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    fx = models.FloatField(db_column='FX')  # Field name made lowercase.
    fy = models.FloatField(db_column='FY')  # Field name made lowercase.
    fz = models.FloatField(db_column='FZ')  # Field name made lowercase.
    resultantf = models.FloatField(db_column='RESULTANTF')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    mx = models.FloatField(db_column='MX')  # Field name made lowercase.
    my = models.FloatField(db_column='MY')  # Field name made lowercase.
    mz = models.FloatField(db_column='MZ')  # Field name made lowercase.
    resultantm = models.FloatField(db_column='RESULTANTM')  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.
    type = models.TextField(db_column='TYPE', blank=True, null=True)  # Field name made lowercase.
    res_tag = models.TextField(db_column='RES_TAG', blank=True, null=True)  # Field name made lowercase.
    res_guid = models.TextField(db_column='RES_GUID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_RESTRAINTS'


class OutputRestraintsSummary(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    node_name = models.TextField(db_column='NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    fx = models.FloatField(db_column='FX')  # Field name made lowercase.
    fy = models.FloatField(db_column='FY')  # Field name made lowercase.
    fz = models.FloatField(db_column='FZ')  # Field name made lowercase.
    resultantf = models.FloatField(db_column='RESULTANTF')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    mx = models.FloatField(db_column='MX')  # Field name made lowercase.
    my = models.FloatField(db_column='MY')  # Field name made lowercase.
    mz = models.FloatField(db_column='MZ')  # Field name made lowercase.
    resultantm = models.FloatField(db_column='RESULTANTM')  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.
    type = models.TextField(db_column='TYPE', blank=True, null=True)  # Field name made lowercase.
    res_tag = models.TextField(db_column='RES_TAG', blank=True, null=True)  # Field name made lowercase.
    res_guid = models.TextField(db_column='RES_GUID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_RESTRAINTS_SUMMARY'


class OutputStress(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    piping_code = models.TextField(db_column='PIPING_CODE', blank=True, null=True)  # Field name made lowercase.
    check_status = models.TextField(db_column='CHECK_STATUS', blank=True, null=True)  # Field name made lowercase.
    axial_stressf = models.FloatField(db_column='AXIAL_STRESSF')  # Field name made lowercase.
    bending_stressf = models.FloatField(db_column='BENDING_STRESSF')  # Field name made lowercase.
    torsion_stressf = models.FloatField(db_column='TORSION_STRESSF')  # Field name made lowercase.
    hoop_stressf = models.FloatField(db_column='HOOP_STRESSF')  # Field name made lowercase.
    stress_units = models.TextField(db_column='STRESS_UNITS', blank=True, null=True)  # Field name made lowercase.
    tresdmaxf = models.FloatField(db_column='TRESDMAXF')  # Field name made lowercase.
    sifinf = models.FloatField(db_column='SIFINF')  # Field name made lowercase.
    sifoutf = models.FloatField(db_column='SIFOUTF')  # Field name made lowercase.
    code_stressf = models.FloatField(db_column='CODE_STRESSF')  # Field name made lowercase.
    allow_stressf = models.FloatField(db_column='ALLOW_STRESSF')  # Field name made lowercase.
    prct_strf = models.FloatField(db_column='PRCT_STRF')  # Field name made lowercase.
    axial_stresst = models.FloatField(db_column='AXIAL_STRESST')  # Field name made lowercase.
    bending_stresst = models.FloatField(db_column='BENDING_STRESST')  # Field name made lowercase.
    torsion_stresst = models.FloatField(db_column='TORSION_STRESST')  # Field name made lowercase.
    hoop_stresst = models.FloatField(db_column='HOOP_STRESST')  # Field name made lowercase.
    tresdmaxt = models.FloatField(db_column='TRESDMAXT')  # Field name made lowercase.
    sifint = models.FloatField(db_column='SIFINT')  # Field name made lowercase.
    sifoutt = models.FloatField(db_column='SIFOUTT')  # Field name made lowercase.
    code_stresst = models.FloatField(db_column='CODE_STRESST')  # Field name made lowercase.
    allow_stresst = models.FloatField(db_column='ALLOW_STRESST')  # Field name made lowercase.
    prct_strt = models.FloatField(db_column='PRCT_STRT')  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OUTPUT_STRESS'


class RestraintExcludeTableUser(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'RESTRAINT_EXCLUDE_TABLE_USER'


class RestraintTypes(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    res_typeid = models.IntegerField(db_column='RES_TYPEID')  # Field name made lowercase.
    res_type = models.TextField(db_column='RES_TYPE', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'RESTRAINT_TYPES'


class SifOrTeeType(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True, null=True)  # Field name made lowercase.
    siftypeid = models.IntegerField(db_column='SIFTYPEID')  # Field name made lowercase.
    sif_tee_type = models.TextField(db_column='SIF_TEE_TYPE', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'SIF_OR_TEE_TYPE'


class Efmigrationshistory(models.Model):
    migrationid = models.CharField(db_column='MigrationId', primary_key=True, max_length=150)  # Field name made lowercase.
    productversion = models.CharField(db_column='ProductVersion', max_length=32)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = '__EFMigrationsHistory'


class Aspnetroleclaims(models.Model):
    id = models.IntegerField(db_column='Id', primary_key=True)  # Field name made lowercase.
    roleid = models.ForeignKey('Aspnetroles', models.DO_NOTHING, db_column='RoleId')  # Field name made lowercase.
    claimtype = models.TextField(db_column='ClaimType', blank=True, null=True)  # Field name made lowercase.
    claimvalue = models.TextField(db_column='ClaimValue', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'aspnetroleclaims'


class Aspnetroles(models.Model):
    id = models.CharField(db_column='Id', primary_key=True, max_length=767)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=256, blank=True, null=True)  # Field name made lowercase.
    normalizedname = models.CharField(db_column='NormalizedName', unique=True, max_length=256, blank=True, null=True)  # Field name made lowercase.
    concurrencystamp = models.TextField(db_column='ConcurrencyStamp', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'aspnetroles'


class Aspnetuserclaims(models.Model):
    id = models.IntegerField(db_column='Id', primary_key=True)  # Field name made lowercase.
    userid = models.ForeignKey('Aspnetusers', models.DO_NOTHING, db_column='UserId')  # Field name made lowercase.
    claimtype = models.TextField(db_column='ClaimType', blank=True, null=True)  # Field name made lowercase.
    claimvalue = models.TextField(db_column='ClaimValue', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'aspnetuserclaims'


class Aspnetuserlogins(models.Model):
    loginprovider = models.CharField(db_column='LoginProvider', primary_key=True, max_length=128)  # Field name made lowercase.
    providerkey = models.CharField(db_column='ProviderKey', max_length=128)  # Field name made lowercase.
    providerdisplayname = models.TextField(db_column='ProviderDisplayName', blank=True, null=True)  # Field name made lowercase.
    userid = models.ForeignKey('Aspnetusers', models.DO_NOTHING, db_column='UserId')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'aspnetuserlogins'
        unique_together = (('loginprovider', 'providerkey'),)


class Aspnetuserroles(models.Model):
    userid = models.OneToOneField('Aspnetusers', models.DO_NOTHING, db_column='UserId', primary_key=True)  # Field name made lowercase.
    roleid = models.ForeignKey(Aspnetroles, models.DO_NOTHING, db_column='RoleId')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'aspnetuserroles'
        unique_together = (('userid', 'roleid'),)


class Aspnetusers(models.Model):
    id = models.CharField(db_column='Id', primary_key=True, max_length=767)  # Field name made lowercase.
    username = models.CharField(db_column='UserName', max_length=256, blank=True, null=True)  # Field name made lowercase.
    normalizedusername = models.CharField(db_column='NormalizedUserName', unique=True, max_length=256, blank=True, null=True)  # Field name made lowercase.
    email = models.CharField(db_column='Email', max_length=256, blank=True, null=True)  # Field name made lowercase.
    normalizedemail = models.CharField(db_column='NormalizedEmail', max_length=256, blank=True, null=True)  # Field name made lowercase.
    emailconfirmed = models.TextField(db_column='EmailConfirmed')  # Field name made lowercase. This field type is a guess.
    passwordhash = models.TextField(db_column='PasswordHash', blank=True, null=True)  # Field name made lowercase.
    securitystamp = models.TextField(db_column='SecurityStamp', blank=True, null=True)  # Field name made lowercase.
    concurrencystamp = models.TextField(db_column='ConcurrencyStamp', blank=True, null=True)  # Field name made lowercase.
    phonenumber = models.TextField(db_column='PhoneNumber', blank=True, null=True)  # Field name made lowercase.
    phonenumberconfirmed = models.TextField(db_column='PhoneNumberConfirmed')  # Field name made lowercase. This field type is a guess.
    twofactorenabled = models.TextField(db_column='TwoFactorEnabled')  # Field name made lowercase. This field type is a guess.
    lockoutend = models.DateTimeField(db_column='LockoutEnd', blank=True, null=True)  # Field name made lowercase.
    lockoutenabled = models.TextField(db_column='LockoutEnabled')  # Field name made lowercase. This field type is a guess.
    accessfailedcount = models.IntegerField(db_column='AccessFailedCount')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'aspnetusers'


class Aspnetusertokens(models.Model):
    userid = models.OneToOneField(Aspnetusers, models.DO_NOTHING, db_column='UserId', primary_key=True)  # Field name made lowercase.
    loginprovider = models.CharField(db_column='LoginProvider', max_length=128)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=128)  # Field name made lowercase.
    value = models.TextField(db_column='Value', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'aspnetusertokens'
        unique_together = (('userid', 'loginprovider', 'name'),)



#########

def new_report(tool_name, version, environment, task_id, user_name, desc, rep_path = None):

    if rep_path == None:
        base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
        rep_path = ospath.join(base_dir, 'Temp')

    time = timezone.localtime(timezone.now())
    date = time.date()
    #Verifica se a ferramenta já foi criada se não cria a ferramenta.
    query = TbTools.objects.filter(tool_name=tool_name, tool_version=version)
    if not query:
        query = TbTools(tool_name=tool_name, tool_version=version)
        query.save()
    else:
        query = query[0]
    tool_id = query
    #Verifica se o registro já foi criado se não cria o registro.
    query = TbRegisters.objects.filter(register_date=date, tool_id=tool_id)
    if not query:
        query = TbRegisters(register_date=date, tool_id=tool_id)
        query.save()
    else:
        query = query[0]
    register_id = query
    # Cria o report.
    query_task = TaskResult.objects.get(task_id=task_id)
    query = TbReports(report_time=time, report_environment=environment,
                      register_id=register_id, task_id=query_task, report_user=user_name, report_desc=desc)
    query.save()
    report_id = query.id
    return report_id


def new_document(report_id, ext, doc_name, file, num_os, status, reason, disc, tipo, act, rev, dtime, text_error):
    #Cria o documento.
    report_query = TbReports.objects.get(id=report_id)
    time = timezone.localtime(timezone.now())#Hora finalizado
    qr = TbDocuments(document_ext = ext, document_name = doc_name, document_file = file, document_os = num_os, document_status = status,
                     document_reason = reason, document_disciplina = disc, document_type = tipo, document_act = act, document_rev = rev,
                     document_time=time, document_dtime = dtime, report_id = report_query)
    qr.save()
    document_id = qr
    #Cria os erros
    
    if type(text_error) == dict: #Se for dicionário veio do RoboDoc, uma vez que um doc pode apresentar 'n' erros
        for x in text_error: #Cadastra cada um dos erros presentes
            query = TbErrors(error_desc=text_error[x][0], error_expected_value=text_error[x][1],
                             error_item = x, document_id=qr)
            query.save()

    elif type(text_error) == tuple: #A maioria do ListDoc (99.95%) vem como Tuple, pois é quase improvável detectar dois erros no mesmo doc, mas acontece
        
        query = TbErrors(error_desc = text_error[1], error_expected_value='',
                         error_item = text_error[0], document_id=qr)
        query.save()

    return document_id.id


def update_report(report_id, total, ok, error=0, fail=0):
    #Busca as informações cadastradas
    query = TbReports.objects.get(id=report_id)
    if not query:
        raise Exception('O Report ainda não foi criado')
    #Atualiza o report
    time = timezone.localtime(timezone.now())
    duration = time - query.report_time
    query.report_duration = duration
    query.report_length = total
    query.report_ratio_ok = ok
    query.report_ratio_error = error
    query.report_ratio_fail = fail
    query.save()
    return


def list_doc_cad(doc_id,cod_gr,path_lds,data,autor):
    """
    Realiza os cadastros do list doc

    Returns
    -------
    None
    
    """
    tz = tmz('America/Sao_Paulo')
    qr = TbDocuments.objects.get(id=doc_id)
    #status_rep = qr.id
    query = TbListDoc(list_doc_id = qr,list_doc_gr = cod_gr, list_doc_path = path_lds,
                      list_doc_date = datetime(int(data.split('/')[2]), int(data.split('/')[1]), int(data.split('/')[0]), tzinfo=tz), list_doc_auth = autor)
    query.save()
    doc_id = query.id
    return doc_id


def elapsed_time(basename, delay):
    #Busca o ultimo arquivo criado com o nome fornecido
    query = TbDocuments.objects.filter(document_file__contains=basename).order_by('document_time')
    if query:
        idx = len(query) - 1
        arq = query[idx]
        time = timezone.localtime(timezone.now())
        #Verifica se já passou o intervalo entre verificações.
        elapsed = time - arq.document_time
        if elapsed.seconds > delay:
            return True
        else:
            return False
    return True


def verify_doc_version(nome_doc, new_tool_version):
    #Verifica se o documento já foi revisado na versão atual da ferramenta.
    query = TbDocuments.objects.filter(document_name=nome_doc).order_by('document_time')
    if query:
        idx = len(query) - 1
        arq = query[idx]
        old_tool_version = arq.report_id.register_id.tool_id.tool_version
        if new_tool_version == old_tool_version:
            return False
    return True


def get_tool_db(tool_name, csv=False, full=True):
    if full:
        query = TbErrors.objects.filter(document_id__report_id__register_id__tool_id__tool_name=tool_name)
        keys = ('task_id', 'tool_version', 'report_user', 'report_desc', 'document_name', 'document_os',
                'document_file', 'document_ext', 'document_time', 'document_status', 'document_reason', 'error_item',
                'error_desc', 'error_expected_value')
    else:
        query = TbReports.objects.filter(register_id__tool_id__tool_name=tool_name)
        keys = ('tool_version', 'report_time', 'report_duration', 'report_length', 'report_ratio_ok',
                'report_ratio_error', 'report_ratio_fail', 'report_environment', 'report_user', 'report_desc')
    if query:
        df = dict.fromkeys(keys, [nan])
        df = DataFrame(df)
        for row in query:
            if full:
                row_document = row.document_id
                row_report = row_document.report_id
                row_register = row_report.register_id
                row_task = row_report.task_id
                row_tool = row_register.tool_id
                values = ([row_task.task_id], [row_tool.tool_version], [row_report.report_user], [row_report.report_desc],
                          [row_document.document_name], [row_document.document_os], [row_document.document_file],
                          [row_document.document_ext], [row_document.document_time], [row_document.document_status],
                          [row_document.document_reason], [row.error_item], [row.error_desc],
                          [row.error_expected_value])
            else:
                row_register = row.register_id
                row_tool = row_register.tool_id
                values = ([row_tool.tool_version], [row.report_time], [row.report_duration],
                          [row.report_length], [row.report_ratio_ok], [row.report_ratio_error],
                          [row.report_ratio_fail], [row.report_environment], [row.report_user],
                          [row.report_desc])
            mat = dict(zip(keys, values))
            mat = DataFrame(mat)
            df = df.append(mat, ignore_index=True)
        df.dropna(inplace=True)
    else:
        return None
    if csv:
        base_dir = Ferramentas().create_path()
        file = ospath.join(base_dir, f'{tool_name}_data.csv')
        df.to_csv(file, index=False)
        return file
    else:
        return df
    return None


def update_task_worker(task_id, user='default'):
    if task_id:
        query = TaskResult.objects.get(task_id=task_id)
        if query:
            query.worker = user
            query.save()
            return True
    return False


def cons_tipos(): #Consulta os tipos item
    return TbTipoItem.objects.all()

def cons_proj(): #Consulta os projetos cadastrados
    return TbProjects.objects.all()

def cons_disc():
    return TbDisciplina.objects.all()

def list_doc_cons(tb,item):
    if tb == 'tipo': #Se for consulta de tipo_item, retorna a correspondência
        return TbTipoItem.objects.filter(desc = item)
    elif tb == 'disp':
        return TbDisciplina.objects.filter(disciplina_en = item)
    elif tb == 'fin':
        return TbFinalidades.objects.filter(andritz = item)
    elif tb == 'key':
        return TbChaves.objects.all()


def ld_path(doc,rev):
    """
    
    Parameters
    ----------
    doc : STR
        Código do documento no greendocs.
    rev : STR
        Revisão do documento no greendocs.

    Returns
    -------
    O caminho do documento em questão no servidor para realização do upload OU
    False se não encontrou  caminho do documento na revisão
    """
    cons_doc = TbDocuments.objects.filter(doc) #Recebe todas as versões do documento
    
    for doc in cons_doc: #Varre todos, até encontrar a revisão em questão
        qr = TbListDoc.objects.objects.filter(list_doc_id = cons_doc.list_doc_id)
        if qr.list_doc_rev == rev: #Se a revisão do documento em questão for igual
            return qr.list_doc_path #Retorna o caminho do item
    
    return False #Retorna falso se não encontrou
    
def update_disp(d_pt,d_en,ap): #Atualiza a tabela 
    qr = TbDisciplina(disciplina_pt = d_pt, disciplina_en = d_en, aprovador = ap)
    qr.save() #Salva a query executada


def update_tipo(d,tipo): #Atualiza a tabela de tipos item
    qr = TbTipoItem(desc = d, num = tipo)
    qr.save() #Salva a query executada

    
def update_fin(andr,a): #Atualiza a tabela 
    qr = TbFinalidades(andritz = andr, a1 = a)
    qr.save() #Salva a query executada

    
def update_key(conjunto,bomba): #Atualiza a tabela das chaves com conjunto e bomba
    qr = TbChaves(conj = conjunto, bomb = bomba)
    qr.save() #Salva a query executada

    
def cadastra_list_doc():

    ldocs = ExcelFile(ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))),'static','a1_list_doc.xlsx'))
    disp = ldocs.parse(sheet_name=1) #Carrega as disciplinas
    tipos = ldocs.parse(sheet_name=2) #Carrega os tipos itens disponíveis
    fin = ldocs.parse(sheet_name=3) #Associa as disciplinas à variavel fin
    chaves = ldocs.parse(sheet_name=6) #Carrega as chaves de bombas e equipamentos

    for d in disp.iterrows():
        if not(TbDisciplina.objects.filter(disciplina_pt = d[1][0], disciplina_en = d[1][1], aprovador = d[1][2])):
            update_disp(d[1][0],d[1][1],d[1][2])
            print(d[1][0],d[1][1],d[1][2])

    for tipo in tipos.iterrows():
        if not(TbTipoItem.objects.filter(desc = tipo[1][0], num = tipo[1][1])): #Senão está cadastrado, cadastra
            update_tipo(tipo[1][0],tipo[1][1])
            print(tipo[1][0],tipo[1][1])

    for f in fin.iterrows():
        if not(TbFinalidades.objects.filter(andritz = f[1][0], a1 = f[1][1])): #Senão está cadastrado, cadastra
            update_fin(f[1][0],f[1][1])
            print(f[1][0],f[1][1])

    for key in chaves.iterrows():
        if not(TbChaves.objects.filter(conj = key[1][0], bomb = key[1][1])): #Senão está cadastrado, cadastra
            update_key(key[1][0],key[1][1])
            print(key[1][0],key[1][1])
    cad_status_list_doc() #Cadastra os status do listdoc
    cad_projects() #Cadastra os projetos conforme mapa

def cad_status_list_doc():
    """
    Cadastra os status possíveis das listas geradas
    """
    list_status = ['Documento Novo','Documento Cadastrado','Documento Comentado',
                   'Documento de revisão menor ou igual']
    for status in list_status:
        if not (TbListDocStatus.objects.filter(status_list_doc=status)):  # Senão está cadastrado, cadastra
            qr = TbListDocStatus(status_list_doc=status)
            qr.save()

def cad_projects():
    """
    Cadastra o projeto e seu respectivo ambiente
    ambientes mapeados internos:
    'A1 Engenharia':30020,'A1GED (SoftExpert)':30022,'A1 Energia':30024,'A1 Financeiro':30025,
                'A1 Viagens':30026,'A1 Viabilidade':30027,'A1 Recursos Humanos':30028,
    """
    projetos = {'A1 Engenharia':30020,'WestRock':30030,'IRANI':30041,'BRACELL':30038,'LENZING':30039,'TANAC':30043}
    for projeto in projetos.keys():
        if not (TbProjects.objects.filter(projeto_nome=projeto,projeto_cod=projetos[projeto])):  # Senão está cadastrado, cadastra
            qr = TbProjects(projeto_nome=projeto,projeto_cod=projetos[projeto])
            qr.save() #Salva a query

def dashboards_data(tool=None, os_doc=None, disciplina=None, tipo_doc=None,  description=None,
                    data_inicial=None, data_final=None, all=True):
    """

    Parameters
    tool: str
        Filtro para a ferramenta.
    os_doc : str
        Filtro para o número da OS.
    disciplina : str
        Filtro para a disciplina.
    tipo_doc: str
        Filtro para o tipo de documento
    description: str
        Filtro para a descrição do report
    data_inicial : str
        Filtro para a data inicial. '12-20-2020'
    data_final : str
        Filtro para a data final. '2020-12-9'
    all : bool
        Se verdadeiro traz todos os dados filtrados, se falso traz o ultimo mês.

    Returns
    area_data : list
        Lista com a quantidade de documentos.
    area_week : list
        Lista com as semanas.
    err_data : list
        Lista com quantidade de erros.
    err_week : list
        Lista com o intervalo de semanas
    list_disc : list
        Lista de disciplinas.
    list_os : list
        Lista de OS.
    """
    tz = tmz('America/Sao_Paulo')
    week = timedelta(days=6)
    day = timedelta(days=1)
    # Filtra pela ferramenta
    if tool:
        query = TbDocuments.objects.filter(report_id__register_id__tool_id__tool_name=tool)
    else:
        query = TbDocuments.objects.all()
    #dados
    data = {'area_data': [], 'area_week': [], 'err_data': [], 'err_week': []}
    data['list_os'] = {doc.document_os for doc in query}
    data['list_disc'] = {doc.document_disciplina for doc in query}
    data['list_func'] = {doc.report_id.report_desc for doc in query}
    data['list_type'] = {doc.document_type for doc in query}
    #Se o usuário informar a data inicial e final.
    if data_inicial and data_final:
        data_inicial = [int(x) for x in data_inicial.split('-')]
        date_i = datetime(data_inicial[0], data_inicial[1], data_inicial[2], tzinfo=tz)
        data_final = [int(x) for x in data_final.split('-')]
        date_f = datetime(data_final[0], data_final[1], data_final[2], tzinfo=tz)
        date_range = [date_i, date_f]
        query = query.filter(report_id__report_time__range=date_range)
    query = query.order_by('report_id__report_time')
    if not all and query:
        date_f = query[len(query) - 1].report_id.report_time
        date_i = date_f - timedelta(weeks=4)
        date_range = [date_i, date_f]
        query = query.filter(report_id__report_time__range=date_range)
    #Filtros adicionais
    if os_doc:
        query = query.filter(document_os=os_doc)
    if disciplina:
        query = query.filter(document_disciplina=disciplina)
    if tipo_doc:
        query = query.filter(document_type=tipo_doc)
    if description:
        query = query.filter(report_id__report_desc = description)
    if not query:
        data.update({'area_data':[0], 'area_week':[0], 'err_data':[0], 'err_week':[0],
                     'list_disc':[0, 0, 0, 0, 0, 0, 0, 0, 0]})
        return data
    #Inicialização das variáveis.
    date_i = query[0].report_id.report_time
    date_f = query[len(query) - 1].report_id.report_time
    date_w = date_i + week
    # Gráfico de área.
    while True:
        if date_w > date_f:
            date_w = date_f
        if date_i > date_f:
            break
        date_range = [date_i, date_w]
        query_week = query.filter(report_id__report_time__range=date_range)
        data['area_data'].append(len(query_week))
        data['area_week'].append(date_w.strftime('%d/%m'))
        #Gráfico de barra
        erros = 0
        for doc in query_week:  # Para cada documento da lista dos recebidos
            qr_err = TbErrors.objects.filter(document_id=doc.id)  # Faz consulta pelo ID do doc em questão
            if qr_err:
                for err in qr_err:
                    if err.error_item != 0:  # Se o item de erro for diferente de 0
                        erros += 1  # Acrescenta um erro
        data['err_data'].append(erros)
        data['err_week'].append(date_i.strftime('%d/%m')+' - '+date_w.strftime('%d/%m'))
        #Próxima semana
        date_i = date_w + day
        date_w += week + day
    #Gráfico de pizza
    disciplinas = []
    for doc in query:  # Para cada documento da lista dos recebidos
        disciplinas.append(doc.document_disciplina)  # Coloca na lista a disciplina em questão
    all_disc = ['A - Automação', 'M - Mecânica', 'C - Civil/Estrutura Metálica', 'E - Elétrica',
                'I - Instrumentação', 'M - Tubulação', 'S - Suprimentos', 'G - Gerenciamento', 'P - Processo']
    data['list_disc'] = [disciplinas.count(dc) for dc in all_disc]
    return data


def cons_week_err(tool_name, date_range): #Consulta os erros do list doc na semana
    query = TbDocuments.objects.filter(report_id__report_time__range=date_range).order_by('report_id__report_time')
    query_week = query.filter(report_id__register_id__tool_id__tool_name=tool_name) #Restringe pela ferramenta listdoc
    for doc in query_week: #Para cada documento na query semanal
        qr_err = TbErrors.objects.filter(document_id=doc.id)  # Faz consulta pelo ID do doc em questão
        if qr_err: #Se encontrou o erro
            for err in qr_err: #Para cada erro na query de erros
                if err.error_item != 0:  # Se o item de erro for diferente de 0
                    query_week.exclude(document_id=doc.id) #Retira o ID que não apresenta erro da Query
    return query_week #Ao final do processo retorna a query com os documentos que apresentam erros


def get_history(os_doc=None, disciplina=None, tipo_doc=None,  description=None,
                    data_inicial=None, data_final=None, all=True):
    """
    Parameters
    os_doc : str
        Filtro para o número da OS.
    disciplina : str
        Filtro para a disciplina.
    tipo_doc: str
        Filtro para o tipo de documento
    description: str
        Filtro para a descrição do report
    data_inicial : str
        Filtro para a data inicial. '12-20-2020'
    data_final : str
        Filtro para a data final. '2020-12-9'
    all : bool
        Se verdadeiro traz todos os dados filtrados, se falso traz o ultimo mês.

    Returns
    bar_data_in : list
        Lista com a quantidade de documentos na atividade upload.
    bar_data_out : list
        Lista com a quantidade de documentos na atividade finalizado.
    bar_data_dif : list
        Lista com a diferença da quantidade entre as duas atividades.
    bar_week : list
        Lista com o intervalo de semanas.
    """
    tz = tmz('America/Sao_Paulo')
    week = timedelta(days=7)
    day = timedelta(days=1)
    # Se o usuário informar a data inicial e final.
    if data_inicial and data_final:
        data_inicial = [int(x) for x in data_inicial.split('-')]
        date_i = datetime(data_inicial[0], data_inicial[1], data_inicial[2], tzinfo=tz)
        data_final = [int(x) for x in data_final.split('-')]
        date_f = datetime(data_final[0], data_final[1], data_final[2], tzinfo=tz)
        date_range = [date_i, date_f]
        query = TbHistory.objects.filter(history_date__range=date_range).order_by('history_date')
    else:
        query = TbHistory.objects.all().order_by('history_date')
    if not all and query:
        date_f = query[len(query) - 1].history_date
        date_i = date_f - timedelta(weeks=4)
        date_range = [date_i, date_f]
        query = query.filter(history_date__range=date_range)
    if os_doc:
        query = query.filter(history_document_os=os_doc)
    if disciplina:
        query = query.filter(history_document_disciplina=disciplina)
    if tipo_doc:
        query = query.filter(history_document_type=tipo_doc)
    if description:
        if 'externo' in description:
            query = query.filter(history_document_act__contains='EXT')
        else:
            query = query.exclude(history_document_act__contains='EXT')
    if not query:
        data = {'bar_data_in': [0], 'bar_data_out': [0], 'bar_data_dif': [0], 'bar_week': [''], 'week_data_in': [0],
                'week_data_out': [0], 'week_data_dif': [0], 'days': ['']}
        return data
    # Gráfico de barra com o histórico.
    date_i = query[0].history_date
    date_f = query[len(query) - 1].history_date
    #date_w sempre deve ser uma sexta feira. (4, Friday)
    days = 5 - date_i.weekday()
    if days < 0:
        #Caso a quantidade de dias seja um valor negativo.
        days = 7 + days
    date_w = date_i + timedelta(days=days)
    data = {'bar_data_in': [], 'bar_data_out': [], 'bar_data_dif' : [], 'bar_week' : [], 'week_data_in' : [],
            'week_data_out' : [], 'week_data_dif' : [], 'days' : []}
    documents_dif_history = {}
    while True:
        if date_w > date_f:
            date_w = date_f
        if date_i > date_f:
            break
        date_range = [date_i, date_w]
        query_week = query.filter(history_date__range=date_range)
        data_in = query_week.filter(history_document_act__contains='Upload')
        data_out = query_week.filter(history_document_act__contains='Finalizado')
        documents_in = [x.history_document_name for x in data_in]
        documents_out = [x.history_document_name for x in data_out]
        len_data_in = len(data_in)
        len_data_out = len(data_out)
        #Documentos em pendência essa semana acrescido dos documentos em pendência da semana passada.
        documents_dif = [x for x in documents_in if x not in documents_out]
        documents_dif += [x for x in documents_dif_history if x not in documents_out]
        documents_dif_history = set(documents_dif)
        #dados do mês
        data['bar_data_in'].append(len_data_in)
        data['bar_data_out'].append(len_data_out)
        data['bar_data_dif'].append(len(documents_dif_history))
        data['bar_week'].append(date_i.strftime('%d/%m')+' - '+date_w.strftime('%d/%m'))
        # Próxima semana, date_i será sábado.
        date_i = date_w + day
        date_w += week
    # dados da ultima semana
    date_day = date_f - timedelta(days=6)
    date_range = [date_day, date_f]
    query_days = query.filter(history_date__range=date_range)
    data_in = query_days.filter(history_document_act__contains='Upload')
    data_out = query_days.filter(history_document_act__contains='Finalizado')
    documents_dif_history = {}
    while date_day <= date_f:
        documents_in = [x.history_document_name for x in data_in.filter(history_date=date_day)]
        documents_out = [x.history_document_name for x in data_out.filter(history_date=date_day)]
        len_week_in = len(documents_in)
        len_week_out = len(documents_out)
        #
        documents_dif = [x for x in documents_in if x not in documents_out]
        documents_dif += [x for x in documents_dif_history if x not in documents_out]
        documents_dif_history = set(documents_dif)
        data['week_data_in'].append(len_week_in)
        data['week_data_out'].append(len_week_out)
        data['week_data_dif'].append(len(documents_dif_history))
        data['days'].append(date_day.strftime('%d/%m'))
        date_day += day
    return data


def cad_templates(ambiente,os,path,nome,user,tipo_item,disc):
    """
    Cadastra o template em questão tendo como base os inputs: (Parameters)
    ----------
    ambiente: STR
        Ambiente de projeto selecionado (engenharia, WestRock, etc...)
    os : STR
        Código da ordem de serviço escolhido pelo usuário.
    path : STR
        Caminho do template cadastrado no servidor.
    nome: STR
        Nome do template fornecido pelo usuário
    user : STR
        Usuário que cadastrou o documento.
    tipo_item : STR
        Código do greendocs para o tpo de item a ser cadastrado, por padrão é documento externo.
    disc : STR
        Disciplina do documento que será cadastrado, por algum motivo a documentação precisa desse dado
        ESSA INFORMAÇÃO DEVE SER SERIALIZADA POSTERIORMENTE
    Returns
    ---------
        None.

    from weba1.models import cad_templates


    """
    qr = TbTemplates(template_ambiente=ambiente,template_os=os,template_path=path,template_nome=nome,template_user=user,
                     template_tipo_item=tipo_item,template_data=timezone.localtime(timezone.now()),template_disc=disc)
    qr.save()  # Salva a query executada
    return qr.id #Retorna o ID

def cad_crops(id,cortes): #Cadastra vários crops usando o ID e os cortes
    if cortes:
        for corte in cortes.keys(): #Para cada atributo relacionado ao corte
            cad_crop(id,corte,cortes[corte])

def cad_crop(tem_id,atributo,pos):
    """
    Cadastra o corte em questão tendo como base os inputs: (Parameters)
    ----------
    tem_id: STR
        Id do template cadastrado relacionado a um dos cortes
    atributo : STR
        Código da ordem de serviço escolhido pelo usuário.
    pos : STR
        Caminho do template cadastrado no servidor.
    Returns
    -------
    None
    """
    qr = TbCrops(crop_id=tem_id,crop_atributo=atributo,crop_x1=pos[0],crop_y1=pos[1],crop_x2=pos[2],crop_y2=pos[3])
    qr.save()  # Salva a query executada


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def cons_template(os,ambiente,nome_template):
    """
    Essa função retorna um dicionário do template selecionado para verificação
    """
    cons_temp = TbTemplates.objects.filter(template_os=os).filter(template_ambiente=ambiente).filter(template_nome__contains=nome_template)
    id = cons_temp[len(cons_temp)-1] #Recebe o cadastro mais atual do item (não aceita índice negativo)
    cons_crops = TbCrops.objects.filter(crop_id=id) #Filtra os cortes com ID daquele template
    atributos = list() #Cria lista dos atributos do corte em questão
    coords = list()#Cria lista de coordenadas em que o corte se ajusta
    for crop in cons_crops:
        atributos.append(crop.crop_atributo)
        coords.append([crop.crop_x1,crop.crop_y1,crop.crop_x2,crop.crop_y2]) #Incrementa uma lista na lista de posições

    dict_cortes = {};i = 0 #Cria dicionário dos cortes
    for atrib in atributos:
        dict_cortes[atrib] = coords[i]; i+=1 #Popula o dicionário e incrementa uma posição na lista das coordenadas

    return dict_cortes #Retorna o dicionário dos cortes

@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def update_history(self, date=None):
    """
    Atualiza o histórico de documentos

    -------
    date : str
        data no formato d/m/Y
    """

    if not date:
        time = timezone.localtime(timezone.now())
        today = time.date()
        date = today.strftime('%d/%m/%Y')
    else:
        time = datetime.strptime(date, '%d/%m/%Y')
        today = time.date()
    #busca os documentos em cada atividade
    ambiente = 'greendocs.a1.ind.br'
    busca = ((30020, 30024, 'Finalizado'), (30020, 30029, 'Finalizado EXT'),
             (30020, 30024, 'Upload Responsável'), (30020, 30029, 'Upload Responsável EXT'))
    for projeto, tipo_item, atividade in busca:
        #Verifica se precisa pegar todos os documentos ou somente os de hoje.
        url = (f"https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&"
                "camposPesquisa={" f"16:'0|_|Docs de Projeto - {atividade}'"
                f",'Entrega_realizada':'{date}'"
                "}&retornaMetadados=True")
        request1 = get(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        response_doc = request1.json()
        for document in response_doc:
            document_name, document_rev, document_act = document['Nome_Documento'], document['NumeroRevisao'], document['NomeAtividade']
            request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={document_name}&TipoItem={tipo_item}",
                           auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            document = request1.json()
            document_os, document_disciplina, document_type = document['Numero_da_OS'], document.get('Disciplina', '-'), document.get('Tipo_de_documento', '-')
            entrega_realizada = document.get('Entrega_realizada')
            history_date = datetime.strptime(entrega_realizada, '%d/%m/%Y %H:%M:%S').date()
            # Verifica se o documento já foi cadastrado.
            query = TbHistory.objects.filter(history_document_name=document_name,
                                             history_document_rev=document_rev,
                                             history_document_act=document_act)
            #Verifica se é para inserir ou atualizar o dado.
            if not query:
                #Cadastra novo documento
                query = TbHistory(history_document_name=document_name, history_document_act=document_act,
                                  history_document_rev=document_rev, history_document_os=document_os,
                                  history_document_disciplina=document_disciplina,
                                  history_document_type=document_type,
                                  history_date=today)
                query.save()
                if 'Finalizado' in document_act:
                    #Verifica se o documento finalizado já foi cadastrado como upload.
                    if 'EXT' in atividade:
                        atividade_upload = f'Upload Responsável EXT'
                    else:
                        atividade_upload = f'Upload Responsável'
                    query = TbHistory.objects.filter(history_document_name=document_name,
                                                     history_document_rev=document_rev,
                                                     history_document_act=atividade_upload)
                    if not query:
                        #Cadastra o upload no dia da entrega realizada.
                        query = TbHistory(history_document_name=document_name,
                                          history_document_act=atividade_upload,
                                          history_document_rev=document_rev,
                                          history_document_os=document_os,
                                          history_document_disciplina=document_disciplina,
                                          history_document_type=document_type,
                                          history_date=history_date)
                        query.save()
                    else:
                        # atualiza a data de upload
                        query.history_date = history_date
                        query.save()

            elif 'Upload' in document_act:
                #Atualiza a data de upload
                query.history_date = history_date
                query.save()

def fix_history(days):
    time = timezone.localtime(timezone.now())
    date_f = time.date()
    date_i = date_f - timedelta(days=days)
    date_range = [date_i, date_f]
    query = TbHistory.objects.filter(history_date__range=date_range)
    ambiente = 'greendocs.a1.ind.br'
    total = len(query)
    c = 0
    for row in query:
        nome_doc = row.history_document_name
        atividade = row.history_document_act
        if 'EXT' in atividade:
            tipo_item = 30029
        else:
            tipo_item = 30024
        request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}",
                       auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        document = request1.json()
        document_type = document.get('Tipo_de_documento', '-')
        row.history_document_type = document_type
        row.save()
        c+=1
        print(f'{c} de {total}')


class ProgressTask(Task):
    def __call__(self, *args, **kwargs):
        """In celery task this function call the run method, here you can
        set some environment variable before the run of the task"""
        #Variavéis de ambiente.
        self.total = kwargs.get('total')
        self.sleep_duration = kwargs.get('duration')
        self.progress = ProgressRecorder(self)
        self.start_task()
        #Variáveis do celery.
        return self.run(*args, **kwargs)
        """
        _task_stack.push(self)
        self.push_request(args=args, kwargs=kwargs)
        try:
            return self.run(*args, **kwargs)
        finally:
            self.pop_request()
            _task_stack.pop()
        """

    def start_task(self):
        if not self.request.called_directly:
            self.progress.set_progress(0, 1, 'iniciando a tarefa...')
            task_id = self.request.id
            query = TaskResult.objects.get(task_id=task_id)
            if query:
                self.progress.set_progress(1, 1, 'Tarefa iniciada.')
                return True
            else:
                self.progress.set_progress(1, 1, 'Falha ao iniciar a tarefa.')
                raise Exception('O id da tarefa não foi encontrado no banco de dados.')
        else:
            print('A tarefa não foi criada, o progresso será exibido no console.')
            return False

    def new_progress(self, total, sleep_duration=None):
        self.total = total
        self.sleep_duration = sleep_duration

    def update_progress(self, current, description=''):
        current = min(current, self.total)
        if not self.request.called_directly:
            self.progress.set_progress(current, self.total, description)
        else:
            print(f'status: {round(100*current/self.total, 2)}%, description: {description}')
        if self.sleep_duration:
            sleep(self.sleep_duration)
        if current < self.total:
            return current + 1
        return self.total

    def sleeping(self):
        #self.new_progress(5,2)
        for i in range(self.total):
            self.update_progress(i, f'Aguarde {self.sleep_duration * (self.total - i)} segundos')
        return 'Done'

@shared_task(bind=True, base=ProgressTask, name='weba1.models.sleeping')
def task_sleeping(self, *args, **kwargs):
    return self.sleeping()