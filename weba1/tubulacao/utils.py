
import pandas as pd
import os as os_lib
import django
from django.db.models import Q
from pathlib import Path
#os_lib.environ.setdefault('DJANGO_SETTINGS_MODULE', 'weba1.weba1.settings')
#django.setup()
from intranet.utils import Person
from tubulacao.models import TbStatus, TbListPipe, TbPipeMain, TbPipePart, TbPipePartTime
from a1hub.models import TbNameArc, TbTypeOfCtrl, TbServiceOrder, TbDiscipline, TbPerson, TbPendency, TbCtrlPendency
from a1hub.models import TbPendencyTime, TbPerson
from pandas.io.sql import read_sql
from intranet.models import TbOs
from flexibilidade.models import TbSystemFlex, TbSystemFlexTime, TbWorkSystemFlex, TbHourPersonFlex

#from django.utils import timezone
from datetime import datetime
from pyodbc import connect, IntegrityError
import pandas as pd

class Query:
    def __init__(self):

        self.conn = conn = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=10.9.8.71;DATABASE=db_a1hub;USER=root;PASSWORD=DLj5uA8qd!"
        self.conn_intra = conn_intra = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_intranet;USER=root;PASSWORD=lembrei"

    def execute(self, query, intra=None):
        """
        Executa a query fornecida.
        """
        if not intra:
            con = connect(self.conn)
        else:
            con = connect(self.conn_intra)

        cursor = con.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha ao executar a query: {query}', e)
        con.commit()  #
        con.close()

    def select_one(self, query, intra=None):
        """
        Retorna uma linha do dado encontrado.
        """
        if not intra:
            con = connect(self.conn)
        else:
            con = connect(self.conn_intra)

        cursor = con.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha ao executar a query: {query}', e)
        data = cursor.fetchone()  #
        con.close()
        return data

    def select_all(self, query, intra=None, data_frame = False):
        """
        Retorna todas as linhas do dado encontrado.
        """
        if not intra:
            con = connect(self.conn)
        else:
            con = connect(self.conn_intra)
        if not data_frame:
            cursor = con.cursor()
            try:
                cursor.execute(query)
            except Exception as e:
                raise Exception(f'Falha ao executar a query: {query}', e)

            data = cursor.fetchall()  #
            con.close()
            return data
        else:
            return read_sql(query, con)


def month_string_to_number(string):
    # função que converte o mes literal em numeral.
    m = {
        'jan': 1,
        'feb': 2,
        'mar': 3,
        'apr': 4,
        'may': 5,
        'jun': 6,
        'jul': 7,
        'aug': 8,
        'sep': 9,
        'oct': 10,
        'nov': 11,
        'dec': 12}
    s = string.strip()[:3].lower()
    try:
        out = m[s]
        return out
    except:
        raise ValueError('Not a month')

class Pipe:

    def select_status_id(self):
        #control_dict = #TbTypeOfCtrl.create_dict(self.tb_os)

        status = TbStatus.objects.filter(Q(tb_st_type_of_ctrl=self.control) & Q(tb_st_id_disc=self.discipline) &
                                    Q(tb_st_work_status=self.status))

        if len(status):
            status = status[0]
            id_status = status.tb_st_id
            return (status, id_status)
        else:
            return (None, None)

    def __init__(self,  tag_str, tb_os, control=None, person=None, num_doc=None, Status=None, Date=None, discipline=None):
        """
        Inicializa o objeto Pipe, se a inicialização não gerar nenhum rize significa que o TAG é valido
        pode se optar por enviar somente control, tag_str e tb_os para só validar os dados, ou pode ser inserido todos os
        parametros para Pipe conseguir inserir os dados no banco de dados.
        @param control: int(), tipo de controle de avanço de linhas, no banco essa informação está em tb_type_of_ctrl
        @param tag_str: str(), tag da linha XXXX-YYY-ZZZZ-A-BBBBB-Sufix necessita estar separado por -
        @param tb_os: obj(), Instancia de tb_service_order
        @param person: obj(),  Instancia de tb_person
        @param num_doc: str(), Numero do documento na a1, não tem nenhum padrão, string até 50 caracteres
        @param Status: str(), string que pode ser P0, P1, P2 ...
        @param Date: str(), data no formato YYYY-MM-DD
        @param discipline: obj(), instancia da taveba tb_discipline
        """
        if type(tag_str) == str:
            self.__list = tag_str.split('-')  # aqui splita a linha
            self.__len_tag = len(self.__list)
        else:
            #arc_error_report(arc.split('.')[0],TAG_STR + "/TAG inválido")  # se der algum erro no split eu nem continuo e coloco o erro em um log local
            raise ValueError("Nao foi possivel fazer um split no tag da linha")
        if self.__len_tag<5:
            raise ValueError("Tag é inválido")

        self.control = control
        self.tag = tag_str
        self.__tag_list = tag_str.split('-')
        self.__hav_t = 'T' in self.__tag_list
        self.__position_area = 0
        self.__position_fluid = 1
        self.__position_sequential = 2
        self.tb_os = tb_os

        if self.__hav_t:
            self.__type = "T"
            self.__position_diameter = 4
            self.__position_spec = 5
        else:
            self.__type = ''
            self.__position_diameter = 3
            self.__position_spec = 4
        if len(self.__tag_list) == 5 and self.__hav_t:
            raise ValueError("Tag Inválido")
        if (not self.__tag_list[self.__position_area].isdigit()) | (not self.__tag_list[self.__position_sequential].isdigit()):
            raise ValueError("Problema com o numero da area")
        if (len(self.__tag_list[self.__position_fluid]) > 3):  # se o fluido não tiver um tamanho de até 3 caracteres então o tag não é válido
            #arc_error_report(arc.split('.')[0], TAG_STR + "/ Fluido inválido")
            raise ValueError("Problema com o nome do fluido")
        if (len(self.__tag_list[self.__position_spec]) > 10):  # se a spec for maior do que 10 caracteres então a tag é inválida
            #arc_error_report(arc.split('.')[0], TAG_STR + "/ Spec Inválida")
            raise ValueError("Spec inválida")

        self.area = self.__tag_list[self.__position_area]
        self.fluid = self.__tag_list[self.__position_fluid]
        self.sequential = self.__tag_list[self.__position_sequential]

        self.tb_list_pipe = TbListPipe.objects.filter(Q(tb_lp_tag_pipe__icontains=f'{self.area}-{self.fluid}-{self.sequential}') & Q(tb_lp_id_so=self.tb_os))
        if not self.tb_list_pipe:
            self.tb_list_pipe = None
        else:
            self.tb_list_pipe = self.tb_list_pipe[0]

        self.diameter = self.__tag_list[self.__position_diameter]
        self.spec = self.__tag_list[self.__position_spec]

        self.__list_suffix = list()
        index = self.__position_spec + 1

        while index < len(self.__tag_list):
            self.__list_suffix.append(self.__tag_list[index])
            index += 1

        self.suffix = '-'.join(self.__list_suffix)
        if (len(self.suffix) > 10):  # seo sufixo for maior do que 10 caracteres então a tag é inválida
            #arc_error_report(arc.split('.')[0], TAG_STR + "/ sufixo Inválido")
            raise ValueError("Sufixo inválido")


        self.Date = None
        self.discipline = None

        self.status_id = None
        self.num_doc = None

        if person:
            self.person = person
            if Status:
                if(Status[0:1] == 'P'):
                    self.status = Status[0:2]
                else:
                    self.status = Status
            else:
                raise ValueError("Status inválido")

            self.Date = Date
            self.discipline = discipline

            self.status, self.status_id = self.select_status_id()
            self.num_doc = num_doc


    def select_id_pipe(self):
        """
        Função que a partir da instancia de Pipe consegue encontrar o id do pipe
        @return: retorna uma tupla (tb_pipe_main, tb_pipe_part)
        """
        tb_pipe_main = TbPipeMain.objects.filter(tb_pm_area=self.area, tb_pm_fluid=self.fluid,
                                             tb_pm_sequential=self.sequential, tb_pm_type=self.__type,
                                             tb_pm_id_lp=self.tb_list_pipe, tb_pm_id_so=self.tb_os)

        if not tb_pipe_main:
            return (None,None)
        else:
            tb_pipe_main=tb_pipe_main[0]


        tb_pipe_part = TbPipePart.objects.filter(tb_pp_id_pm=tb_pipe_main, tb_pp_diameter=self.diameter,
                                        tb_pp_spec=self.spec, tb_pp_suffix=self.suffix)

        if not tb_pipe_part:
            return (tb_pipe_main, None)
        else:
            tb_pipe_part = tb_pipe_part[0]
            return (tb_pipe_main, tb_pipe_part)

    def __str__(self):
        return self.area+'-'+self.fluid+'-'+self.sequential+'-'+self.diameter+'-'+self.spec+'-'+self.suffix

    def insert(self):
        """
        insere no banco o pipe que foi instanciado
        @return: sem retorno
        """
        pipe_main = TbPipeMain.objects.filter(tb_pm_area=self.area, tb_pm_fluid=self.fluid, tb_pm_sequential=self.sequential,
                                        tb_pm_type=self.__type, tb_pm_id_lp=self.tb_list_pipe, tb_pm_id_so=self.tb_os)
        if len(pipe_main):
            tb_pipe_main=pipe_main[0]
        else:
            tb_pipe_main = TbPipeMain(tb_pm_area=self.area, tb_pm_fluid=self.fluid, tb_pm_sequential=self.sequential,
                                        tb_pm_type=self.__type, tb_pm_id_lp=self.tb_list_pipe, tb_pm_id_so=self.tb_os)

            tb_pipe_main.save()

        pipe_part = TbPipePart.objects.filter(tb_pp_id_pm=tb_pipe_main, tb_pp_diameter=self.diameter,
                                             tb_pp_spec=self.spec, tb_pp_suffix=self.suffix)
        if len(pipe_part):
            tb_pipe_part = pipe_part[0]
        else:
            tb_pipe_part = TbPipePart(tb_pp_id_pm=tb_pipe_main, tb_pp_diameter=self.diameter,
                                             tb_pp_spec=self.spec, tb_pp_suffix=self.suffix, tb_pp_ref=self.tag,
                                             tb_pp_doc_numb=self.num_doc, tb_pp_status=1)
            tb_pipe_part.save()
        #verifica no banco a existencia de algum tb_pipe_part_time
        list_ppt = TbPipePartTime.objects.filter(tb_ppt_id_pp=tb_pipe_part)

        if not list_ppt:
            last_state = None
        else:
            list_ppt = list_ppt.latest('tb_ppt_time_update')
            last_state = list_ppt.tb_ppt_id_st
        #se caso o status for igual no banco ele não insere no banco
        if last_state != self.status:
            if type(self.person) == type(TbPerson()):
                tb_pipe_part_time = TbPipePartTime(tb_ppt_id_pp=tb_pipe_part,
                                                         tb_ppt_time_update=self.Date, tb_ppt_id_st=self.status,
                                                         tb_ppt_id_per=self.person, tb_ppt_altern_name=None)
            else:
                tb_pipe_part_time = TbPipePartTime(tb_ppt_id_pp=tb_pipe_part,
                                                         tb_ppt_time_update=self.Date, tb_ppt_id_st=self.status,
                                                         tb_ppt_id_per=None, tb_ppt_altern_name= self.person)
            tb_pipe_part_time.save()

class Tubulacao:

    def __init__(self, num_os):
        """
        Para se instanciar Tubulação é necessario se passar a os
        @param num_os: str(), numero da os
        """
        # nome cabeçalho da lista de linhas que é recebida pelo cliente, essa lista de linha é recebida e convertida em um template que o programa vai ler
        # esse template tem esses 5 campos abaixo.
        self.PID_NO = "PID_NO"
        self.TAG_PIPE = "TAG_PIPE"
        self.MATERIAL = "MATERIAL"
        self.PRESSURE_OPER = "PRESSURE_OPER"
        self.PRESSURE_DESIGN = "PRESSURE_DESIGN"
        self.TEMPERATURE_DESIGN = "TEMPERATURE_DESIGN"
        self.TEMPERATURE_OPER = "TEMPERATURE_OPER"
        self.TYPE = "TYPE"
        self.SUB_DIV_1 = "SUB_DIV_1"
        self.SUB_DIV_2 = "SUB_DIV_2"
        self.SUB_DIV_3 = "SUB_DIV_3"
        self.REV = "REV"

        # nome dos campos que são usados para importar dos reports no pdms#
        self.LINE = "LINHA"
        self.STATUS = ":ABL STATUS DESCRIPTION"
        self.STATUS_2 = "ABL DESCRIPTION"#não será utilizado
        self.STATUS_3 = "ABL %"#não será utilizado
        self.PERSON = ":DESIGN"
        self.N_ISO_A1 = ":NUMA1"
        self.LAST_USER = "LAST USER MODIFIED STATUS"
        self.REF = "REF"#é o nome da linha não a ref do pipe
        self.t_os = TbServiceOrder.objects.get(tb_so_num=num_os)
        self.control = TbTypeOfCtrl.objects.get(tb_toc_id_so=self.t_os).tb_toc_tub
        self.discipline = TbDiscipline.objects.get(tb_disc_name='TUBULAÇÃO')
        self.num_os_id = self.t_os.tb_so_id
        self.person = None
        self.alternative_name = None
        self.pipe = None
        self.date = datetime.now()

    def import_list(self, diretorio):
        """
        Função para importar a lista de linhas que vem do cliente, é necessário instanciar um objeto TUBULAÇÂO com o numero de os
        para que essa importação funcione, a função abre o arquivo que é mandado por diretório e insere dentro do banco
        @param diretorio: diretório para abrir vários arquivos do tipo csv. Ex. C:/temp/
        @return:True para inserções ok, False para problemas nas inserções.
        """
        if not self.num_os_id:
            return False

        list_dir = os_lib.listdir(diretorio)
        for arc in list_dir:
            #abre o arquivo e coloca null no lugar dos nan
            df = pd.read_csv(diretorio + arc, encoding='latin-1', sep=";", header=0, error_bad_lines=False)
            df = df.fillna(value='NULL')

            if not((self.PID_NO in df.columns) & (self.TAG_PIPE in df.columns) & (self.MATERIAL in df.columns) &
                    (self.PRESSURE_OPER in df.columns) & (self.TEMPERATURE_OPER in df.columns) & (self.TEMPERATURE_DESIGN in df.columns) &
                    (self.TYPE in df.columns) & (self.SUB_DIV_1 in df.columns) & (self.SUB_DIV_2 in df.columns) & (self.SUB_DIV_3 in df.columns)) :
                #verifica se as colunas estão presentes no arquivo que está abrindo, caso não tenha alguma das colunas então passa para o proximo arquivo
                continue
            rows = df[[self.PID_NO, self.TAG_PIPE, self.MATERIAL, self.PRESSURE_OPER, self.TEMPERATURE_OPER,
                       self.TEMPERATURE_DESIGN, self.PRESSURE_DESIGN, self.TYPE, self.SUB_DIV_1, self.SUB_DIV_2,
                       self.SUB_DIV_3, self.REV]]

            id_os = self.num_os_id

            for index, row in rows.iterrows():
                tb_list_pipe = TbListPipe(
                    #insere no banco de dados
                    tb_lp_id_so=self.t_os, tb_lp_pid_no=row[self.PID_NO], tb_lp_tag_pipe=row[self.TAG_PIPE],
                    tb_lp_material=row[self.MATERIAL],tb_lp_temperature_oper=row[self.TEMPERATURE_OPER],
                    tb_lp_pressure_oper=row[self.PRESSURE_OPER], tb_lp_temperature_design=row[self.TEMPERATURE_DESIGN],
                    tb_lp_pressure_design=row[self.PRESSURE_DESIGN], tb_lp_type=row[self.TYPE], tb_lp_rev=row[self.REV],
                    tb_lp_pipe_hack=None, tb_lp_sub_div_1=row[self.SUB_DIV_1],tb_lp_sub_div_2 =row[self.SUB_DIV_2],
                    tb_lp_sub_div_3=row[self.SUB_DIV_3])
                try:
                    tb_list_pipe.save()
                except django.db.utils.IntegrityError:
                    continue
        return True

    def import_reports(self, diretorio):
        """
        Função que realiza a inserção dos reports de tubulação no banco de dados
        @param diretorio: path onde estão os reports para uma os
        @return: sem retorno
        """
        #dirt = "P:\\SEA\\Reports\\OS-2121"

        list_dirt = (sorted(Path(diretorio).iterdir(), key=os_lib.path.getmtime))
        list_dirt_sort = list()
        len_dir = len(diretorio) + 1  # faço isso para ordernar o a lista pela data
        # ordenamento pela data.

        for i in range(len(list_dirt)):
            try:
                list_dirt_sort.append(
                    str(list_dirt[i])[len_dir:])  # list_dirt_sort.append(list_dirt[i].replace("C:\\Planejamento\\", ''))
            except:
                continue

        for arc in list_dirt_sort:  # pego a lista que foi ordenada la em cima e faço um for em cima dela

            try:
                item = arc.split('-')[0]  # faço um split no nome do arquivo para verificar a data que ele foi gerado
            except:
                continue

            try:
                arquivo = TbNameArc.objects.get(tb_na_id_so=self.num_os_id, tb_na_name=arc)
            except:
                arquivo = TbNameArc()

            if (item == 'RELATORIO_TUB') & (not arquivo.pk):  # se o arquivo do report é de tubulação e ele ainda não foi inserido no banco então eu insiro
                print(arc)
                print(datetime.now())
                day = (arc.split('-')[-1]).split('.')[0]
                month = month_string_to_number(arc.split('-')[-2])
                year = arc.split('-')[-3]
                date = datetime(int(year), int(month), int(day), 0, 0, 0)
                date_initial = datetime(2020, 1, 3, 0, 0, 0)
                if (date > date_initial):
                    self.date = date
                    print((diretorio + "\\" + arc))  # "C:\Planejamento\RELATORIO_TUB-STAR-3-2020-Jan-7-.csv" RELATORIO_TUB-STAR-3-2020-Apr-1-

                    df = pd.read_csv((diretorio + "\\" + arc), encoding='latin-1', sep=";", header=0,
                                     error_bad_lines=False)
                    try:
                        mat = df[[self.STATUS, self.LINE, self.N_ISO_A1, self.PERSON, self.LAST_USER,
                                  self.REF]]  # seleciono so os campos que vou utilizar no arquivo
                        STT = self.STATUS
                    except KeyError:
                        try:
                            mat = df[[self.STATUS_2, self.LINE, self.N_ISO_A1, self.PERSON, self.LAST_USER, self.REF]]
                            STT = self.STATUS_2
                        except KeyError:
                            try:
                                mat = df[[self.STATUS_3, self.LINE, self.N_ISO_A1, self.PERSON, self.LAST_USER, self.REF]]
                                STT = self.STATUS_3
                            except:
                                continue

                    TbPipePart.objects.filter(tb_pp_id_pm__tb_pm_id_so__tb_so_num='2121').update(tb_pp_status=0)

                    cont = 0
                    for index, row in mat.iterrows():
                        status = row[STT]  # seleciono o status
                        try:
                            N_A1 = str(row[self.N_ISO_A1].translate({ord(i): None for i in '\''}))  # função para tirar possiveis aspas que tenham
                        except AttributeError:
                            #arc_error_report(arc.split('.')[0], "/Linha corrompida")
                            continue
                        tb_person, altern_name = Person.initials_to_person(row[self.PERSON], row[self.LAST_USER])

                        if tb_person:
                            self.person = tb_person
                        elif altern_name:
                            self.person = altern_name
                        else:
                            continue
                        try:
                            self.pipe = Pipe(row[self.LINE][1:], self.t_os, control=self.control, person=self.person,
                                             Status=row[STT], Date=self.date, discipline=self.discipline,
                                             num_doc=row[self.N_ISO_A1])
                            self.pipe.insert()
                        except ValueError:
                            continue



                    arquivo = TbNameArc(tb_na_id_so=self.t_os, tb_na_name=arc)
                    arquivo.save()
                        #TAG = line_2_tag(row[LINE], initials_To_name(row[PERSON], row[LAST_USER]), arc, status, date)

        #Select_id_from_os(2121)

    def retun_pipe(self, Tag):
        try:
            return Pipe(Tag, self.t_os)
        except ValueError:
            return None

class HourPerson:
    def __init__(self, per: TbPerson, hour):
        self.person = per
        self.hour = float(hour)

    def __eq__(self, other_per):
        return self.person.tb_per_id == other_per.tb_per_id

    def add_hour(self, hour):
        self.hour = self.hour + float(hour)


def sft_to_date(sft:TbSystemFlexTime):
    if sft:
        return sft.tb_sft_time_update
    else:
        return None

def last_status(sys:TbSystemFlex):

    try:
        sft = TbSystemFlexTime.objects.filter(tb_sft_id_sf=sys).latest('tb_sft_time_update')
    except:
        return None

    if sft:
        return sft.tb_sft_id_st.tb_st_work_status
    else:
        return None

def Funcao(num_os):
    """
    t_os = TbServiceOrder.objects.get(tb_so_num=num_os)
    sys_flex = TbSystemFlex.objects.filter(tb_sf_id_so=t_os).select_related()
    status_1 = TbStatus.objects.get(tb_st_work_status='Liberado para cálculo (F1)')
    status_2 = TbStatus.objects.get(tb_st_work_status='Em análise (F2)')
    status_3 = TbStatus.objects.get(tb_st_work_status='Calculado (F3)')
    status_4 = TbStatus.objects.get(tb_st_work_status='Tubulação ajustada (F4)')

    columns = ['atividade_sistema', 'linhas_totais', 'linhas_calculo', 'projeto', 'responsavel', 'retrabalho',
              'F1', 'F2', 'F3', 'F4', 'status_atual', 'conexao', 'obs', 'rev', 'hyd', 'sus', 'ope', 'freq',
              'notes', 'link_relatorio', 'Horas_pesssoas']



    df = pd.DataFrame(columns=columns)

    for sys in sys_flex:
        last = last_status(sys)
        sys_flex = sys

        try:
            wsf = sys.tbworksystemflex
        except:
            wsf = None

        D_F1 = sft_to_date(TbSystemFlexTime.objects.filter(Q(tb_sft_id_sf=sys) & Q(tb_sft_id_st=status_1)).first())
        D_F2 = sft_to_date(TbSystemFlexTime.objects.filter(Q(tb_sft_id_sf=sys) & Q(tb_sft_id_st=status_2)).first())
        D_F3 = sft_to_date(TbSystemFlexTime.objects.filter(Q(tb_sft_id_sf=sys) & Q(tb_sft_id_st=status_3)).first())
        D_F4 = sft_to_date(TbSystemFlexTime.objects.filter(Q(tb_sft_id_sf=sys) & Q(tb_sft_id_st=status_4)).first())


        hpf = TbHourPersonFlex.objects.filter(tb_hpf_id_sf=sys)
        list_per = [].copy()
        dict_person = {}
        for itens in hpf:
            person = itens.tb_hpf_id_per
            hour = itens.tb_hpf_hour
            dict_person['Nome'] = person.tb_per_name
            dict_person['Iniciais'] = person.tb_per_initials
            dict_person['horas'] = hour
            list_per.append(dict_person)
        if wsf:

            line_in_dataframe = [sys.tb_sf_name, wsf.tb_wsf_total_lines, wsf.tb_wsf_calc_lines, wsf.tb_wsf_project,
                                 wsf.tb_wsf_resp_analyze, wsf.tb_wsf_rework, D_F1, D_F2, D_F3, D_F4, last, wsf.tb_wsf_conn_sf,
                                 wsf.tb_wsf_observ, sys.tb_sf_rev, wsf.tb_wsf_hyd, wsf.tb_wsf_sus, wsf.tb_wsf_ope,
                                 wsf.tb_wsf_freq_1, wsf.tb_wsf_notes, wsf.tb_wsf_link, list_per]
        else:
            line_in_dataframe = [sys.tb_sf_name, None, None, None, None, None, D_F1, D_F2, D_F3, D_F4, last,
                                 None, None, sys.tb_sf_rev, None, None, None, None, None, None, list_per]

        dict_data = {columns[i]: line_in_dataframe[i] for i in range(len(columns))}
        df.append(pd.DataFrame.from_dict(dict_data), ignore_index=True)

    return df
    """
    query = f"""
        SELECT sf.tb_sf_name as atividade_sistema,  wsf.tb_wsf_total_lines as linhas_totais, wsf.tb_wsf_calc_lines as linhas_calculo,
        wsf.tb_wsf_project as projeto, wsf.tb_wsf_resp_analyze as responsavel, wsf.tb_wsf_rework as retrabalho, wsf.tb_wsf_conn_sf as conexao,
        per.tb_per_name as Nome, per.tb_per_initials as Iniciais, hpf.tb_hpf_hour,
        wsf.tb_wsf_observ as obs, sf.tb_sf_rev as rev, wsf.tb_wsf_hyd as hyd, wsf.tb_wsf_sus as sus, wsf.tb_wsf_ope as ope, wsf.tb_wsf_freq_1 as freq,
        wsf.tb_wsf_notes as notes, wsf.tb_wsf_link as link, F7. date_f0_1 as estudo, F6.date_f0 as estudo_ok, F5.date_f1_2 as revisao_F1, F4.date_f4 as tub_ajust_F4,
        F3.date_f3 as calculado_F3, F2.date_f2 as analise_F2, F1.date_f1  as liberado_F1
        FROM tb_system_flex as sf
        INNER JOIN tb_work_system_flex as wsf
        on wsf.tb_wsf_id_sf = sf.tb_sf_id
        INNER JOIN tb_service_order as so
        on so.tb_so_id = sf.tb_sf_id_so
        left JOIN tb_hour_person_flex as hpf ON sf.tb_sf_id = hpf.tb_hpf_id 
        left JOIN tb_person as per ON per.tb_per_id = hpf.tb_hpf_id_per
        LEFT JOIN 
        (select sf.tb_sf_id as id_sf_f1, sft.tb_sft_time_update as date_f1 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
        on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
        where st.tb_st_work_status = 'Liberado para cálculo (F1)') AS F1
        ON F1.id_sf_f1 = sf.tb_sf_id
        LEFT JOIN
        (select sf.tb_sf_id as id_sf_f2, sft.tb_sft_time_update as date_f2 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
        on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
        where st.tb_st_work_status = 'Em análise (F2)') AS F2
        ON F2.id_sf_f2 = sf.tb_sf_id
        LEFT JOIN
        (select sf.tb_sf_id as id_sf_f3, sft.tb_sft_time_update as date_f3 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
        on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
        where st.tb_st_work_status = 'Calculado (F3)') AS F3
        ON F3.id_sf_f3 = sf.tb_sf_id
        LEFT JOIN
        (select sf.tb_sf_id as id_sf_f4, sft.tb_sft_time_update as date_f4 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
        on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
        where st.tb_st_work_status = 'Tubulação ajustada (F4)') AS F4
        ON F4.id_sf_f4 = sf.tb_sf_id
        LEFT JOIN
        (select sf.tb_sf_id as id_sf_f1_2, sft.tb_sft_time_update as date_f1_2 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
        on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
        where st.tb_st_work_status = 'Para revisão (F1)') AS F5
        ON F5.id_sf_f1_2 = sf.tb_sf_id
        LEFT JOIN
        (select sf.tb_sf_id as id_sf_f0, sft.tb_sft_time_update as date_f0 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
        on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
        where st.tb_st_work_status = 'OK, estudo concluído') AS F6
        ON F6.id_sf_f0 = sf.tb_sf_id
        LEFT JOIN
        (select sf.tb_sf_id as id_sf_f0_1, sft.tb_sft_time_update as date_f0_1 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
        on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
        where st.tb_st_work_status = 'Em estudo') AS F7
        ON F7.id_sf_f0_1 = sf.tb_sf_id
        WHERE so.tb_so_num = '{num_os}' order by sf.tb_sf_name;
    """
    q = Query()
    list = q.select_all(query, data_frame=True)
    return list
