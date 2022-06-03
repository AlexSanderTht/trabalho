from a1hub.models import TbServiceOrder, TbPerson
from intranet.models import TbAreas, TbFuncoes, TbCgContrato
from msys.models import Eap, Proposta
from .models import *
import pandas as pd
from datetime import datetime, timedelta, date

def revision_hist(data_revision):
    """
    Cria Dataframe para preencher tabela de visualização do histograma
    """
    id_hist_posterior = [os.tb_hist_id for os in TbHistogramas.objects.filter(tb_hist_id_os=int(data_revision['OsNum']),
                                                                             tb_hist_rev=int(data_revision['RevHist']))]
    id_hist_anterior = [os.tb_hist_id for os in TbHistogramas.objects.filter(tb_hist_id_os=int(data_revision['OsNum']),
                                                                              tb_hist_rev=int(data_revision['RevHist'])-1)]
    df_hist_prev = pd.DataFrame({(
        p.tb_load_id_hist.tb_hist_id,
        p.tb_load_id_cg.tb_per_id,
        p.tb_load_id_cg.tb_per_name,
        p.tb_load_id_cl.tb_func_descricao,
        p.tb_load_id_level.tb_level_desc,
        p.tb_load_id_disc.tb_area_id,
        p.tb_load_id_disc.tb_area_descricao,
        p.tb_load_id_tipo.tb_tipo_desc,
        os.tb_so_num,
        p.tb_load_id_eap.eap_nome,
        p.tb_load_obs,
        datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week) - relativedelta(days=6),
        datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week))
        for p in TbLoadPersonWeek.objects.filter(tb_load_id_hist=id_hist_anterior[0])
        for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_id_hist.tb_hist_id_os.pk)})

    df_hist_tbd_prev = pd.DataFrame({(
        p.tb_load_tbd_hist.tb_hist_id,
        0,
        p.tb_load_tbd_name,
        p.tb_load_tbd_id_cl.tb_cl_desc,
        p.tb_load_tbd_id_level.tb_level_desc,
        p.tb_load_tbd_id_disc.tb_area_id,
        p.tb_load_tbd_id_disc.tb_area_descricao,
        p.tb_load_tbd_id_tipo.tb_tipo_desc,
        os.tb_so_num,
        p.tb_load_tbd_id_eap.eap_nome,
        p.tb_load_tbd_obs,
        datetime(p.tb_load_tbd_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_tbd_week) - relativedelta(days=6),
        datetime(p.tb_load_tbd_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_tbd_week))
        for p in TbLoadTbdWeek.objects.filter(tb_load_tbd_hist=id_hist_anterior[0])
        for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_tbd_hist.tb_hist_id_os.pk)
    })

    df_hist_next = pd.DataFrame({(
        p.tb_load_id_hist.tb_hist_id,
        p.tb_load_id_cg.tb_per_id,
        p.tb_load_id_cg.tb_per_name,
        p.tb_load_id_cl.tb_func_descricao,
        p.tb_load_id_level.tb_level_desc,
        p.tb_load_id_disc.tb_area_id,
        p.tb_load_id_disc.tb_area_descricao,
        p.tb_load_id_tipo.tb_tipo_desc,
        os.tb_so_num,
        p.tb_load_id_eap.eap_nome,
        p.tb_load_obs,
        datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week) - relativedelta(days=6),
        datetime(p.tb_load_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_week))
        for p in TbLoadPersonWeek.objects.filter(tb_load_id_hist=id_hist_posterior[0])
        for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_id_hist.tb_hist_id_os.pk)})

    df_hist_tbd_next = pd.DataFrame({(
        p.tb_load_tbd_hist.tb_hist_id,
        0,
        p.tb_load_tbd_name,
        p.tb_load_tbd_id_cl.tb_cl_desc,
        p.tb_load_tbd_id_level.tb_level_desc,
        p.tb_load_tbd_id_disc.tb_area_id,
        p.tb_load_tbd_id_disc.tb_area_descricao,
        p.tb_load_tbd_id_tipo.tb_tipo_desc,
        os.tb_so_num,
        p.tb_load_tbd_id_eap.eap_nome,
        p.tb_load_tbd_obs,
        datetime(p.tb_load_tbd_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_tbd_week) - relativedelta(days=6),
        datetime(p.tb_load_tbd_year, 1, 1).date() + relativedelta(weeks=+p.tb_load_tbd_week))
        for p in TbLoadTbdWeek.objects.filter(tb_load_tbd_hist=id_hist_posterior[0])
        for os in TbServiceOrder.objects.filter(tb_so_id=p.tb_load_tbd_hist.tb_hist_id_os.pk)
    })
    df_hist_next = df_hist_next.append(df_hist_tbd_next, ignore_index=True)
    df_hist_prev = df_hist_prev.append(df_hist_tbd_prev, ignore_index=True)


    return df_hist