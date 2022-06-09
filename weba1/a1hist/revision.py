from a1hub.models import TbServiceOrder, TbPerson
from intranet.models import TbAreas, TbFuncoes, TbCgContrato
from msys.models import Eap, Proposta
from .models import *
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, date

def revision_hist(data_revision):
    """
    Cria Dataframe para preencher tabela de visualização do histograma
    """
    id_hist_posterior = [os.tb_hist_id for os in TbHistogramas.objects.filter(tb_hist_id_os=int(data_revision['OsNum']),
                                                                             tb_hist_rev=int(data_revision['RevHist']))]
    id_hist_anterior = [os.tb_hist_id for os in TbHistogramas.objects.filter(tb_hist_id_os=int(data_revision['OsNum']),
                                                                              tb_hist_rev=int(data_revision['RevHist'])-1)]
    list_hist_old = [(
            p.tb_load_id_hist.tb_hist_id,
            p.tb_load_id_cg.tb_per_id,
            p.tb_load_id_cl.tb_func_id,
            p.tb_load_id_level.tb_level_id,
            p.tb_load_id_disc.tb_area_id,
            p.tb_load_id_tipo.tb_tipo_id,
            os.tb_so_num,
            p.tb_load_id_eap.eap_nome,
            p.tb_load_aloc,
            datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week))
            for p in TbLoadPersonWeek.objects.filter(tb_load_id_hist=id_hist_anterior[0])
            for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_id_hist.tb_hist_id_os.pk)]

    list_hist_new = [(
            p.tb_load_id_hist.tb_hist_id,
            p.tb_load_id_cg.tb_per_id,
            p.tb_load_id_cl.tb_func_id,
            p.tb_load_id_level.tb_level_id,
            p.tb_load_id_disc.tb_area_id,
            p.tb_load_id_tipo.tb_tipo_id,
            os.tb_so_num,
            p.tb_load_id_eap.eap_nome,
            p.tb_load_aloc,
            datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week))
            for p in TbLoadPersonWeek.objects.filter(tb_load_id_hist=id_hist_posterior[0])
            for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_id_hist.tb_hist_id_os.pk)]

    # Range de datas de ambos os histogramas
    # min_date = min(min([j[1] for j in list_hist_old]), min([j[1] for j in list_hist_new]))
    # max_date = max(max([j[1] for j in list_hist_old]), max([j[1] for j in list_hist_new]))

    list_old = [i for i in list_hist_old if i not in list_hist_new]
    list_new = [i for i in list_hist_new if i not in list_hist_old]

    return list_new