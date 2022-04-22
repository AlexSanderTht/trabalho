from .models import *
from a1hub.models import TbServiceOrder, TbPerson
from intranet.models import TbAreas, TbFuncoes
from msys.models import Eap
# import datetime


# def cadastro_log(obj_hist,id_projeto):
#     data = datetime.datetime.now()
#     status = TbHistogramas.objects.filter(tb_hist_id_os=id_projeto)
#     obj_log = TbLogHistogramas.objects.filter(tb_log_id=obj_hist)
#     if obj_log.exists():
#         obj_log = obj_log[0]
#         obj_log.tb_log_id_hist = obj_log
#         obj_log.tb_log_status = status
#         obj_log.tb_log_date = data
#     else:
#         obj_log = TbLogHistogramas(tb_log_id_hist=obj_log,
#                                    tb_log_status=status,
#                                    tb_log_date=data)
#
#         obj_log.save()


def retorna_histograma(id_projeto):
    # Recupera dados únicos existentes no banco através do models.
    tb_service_id_os = TbServiceOrder.objects.get(tb_so_id_os=id_projeto)

    # Filtra QuerySet Histogramas e Verifica se existe no banco para atribuir a revisão e status.
    obj_hist = TbHistogramas.objects.filter(tb_hist_id_os=tb_service_id_os.tb_so_id_os)
    status = 'HOLD'
    if obj_hist.exists():
        obj_hist = obj_hist[0]
    else:
        obj_hist = TbHistogramas(tb_hist_id_os=tb_service_id_os.tb_so_id_os,
                                 tb_hist_rev=0,
                                 tb_hist_status=status)
        obj_hist.save()
    return obj_hist


def objeto_get_data(obj_hist,name_input,id_nome,id_classificacao,id_nivel,id_disciplina,id_rh_ocv,data_ini,data_fim,
                    year_ini,year_fim,id_eap,observ,aloc):
    # Recupera dados únicos existentes no banco através do models.
    tb_custo_id_tipo = TbTipoCusto.objects.get(tb_tipo_id=id_rh_ocv)
    tb_cargo_id_level = TbCargoLevel.objects.get(tb_level_id=id_nivel)
    tb_id_eap = Eap.objects.get(id_eap=id_eap)
    tb_areas_id_disc = TbAreas.objects.get(tb_area_id=id_disciplina)

    if name_input != 'user':
        tb_load_id_cl = TbHistClassificacao.objects.get(tb_cl_id=id_classificacao)
    else:
        tb_load_id_cl = TbFuncoes.objects.get(tb_func_id=id_classificacao)
        tb_id_cg = TbPerson.objects.get(tb_per_id_cg=id_nome)

    # Percorre o ano e semana de acordo com o range de início e fim setado
    for year in range(int(year_ini), int(year_fim) + 1):
        for week in range(int(data_ini), int(data_fim) + 1):
            if name_input != 'user':
                # Cria Objetos acessiveis no models.
                obj_hist_tbd = TbLoadTbdWeek.objects.filter(tb_load_tbd_hist=obj_hist,
                                                            tb_load_tbd_name=id_nome,
                                                            tb_load_tbd_week=week)
                if obj_hist_tbd.exists():
                    obj_hist_tbd = obj_hist_tbd[0]
                    obj_hist_tbd.tb_load_tbd_name = id_nome
                    obj_hist_tbd.tb_load_tbd_id_eap = tb_id_eap
                    obj_hist_tbd.tb_load_tbd_id_cl = tb_load_id_cl
                    obj_hist_tbd.tb_load_tbd_id_level = tb_cargo_id_level
                    obj_hist_tbd.tb_load_tbd_id_disc = tb_areas_id_disc
                    obj_hist_tbd.tb_load_tbd_id_tipo = tb_custo_id_tipo
                    obj_hist_tbd.tb_load_tbd_week = week
                    obj_hist_tbd.tb_load_tbd_year = year
                    obj_hist_tbd.tb_load_tbd_aloc = aloc
                    obj_hist_tbd.tb_load_tbd_obs = observ

                else:
                    obj_hist_tbd = TbLoadTbdWeek(tb_load_tbd_hist=obj_hist,
                                                tb_load_tbd_name=id_nome,
                                                tb_load_tbd_id_eap=tb_id_eap,
                                                tb_load_tbd_id_cl=tb_load_id_cl,
                                                tb_load_tbd_id_level=tb_cargo_id_level,
                                                tb_load_tbd_id_disc=tb_areas_id_disc,
                                                tb_load_tbd_id_tipo=tb_custo_id_tipo,
                                                tb_load_tbd_week=week,
                                                tb_load_tbd_year=year,
                                                tb_load_tbd_aloc=aloc,
                                                tb_load_tbd_obs=observ)
                    obj_hist_tbd.save()
            else:
                # Cria Objetos acessiveis no models.
                obj_hist_cg = TbLoadPersonWeek.objects.filter(tb_load_id_hist=obj_hist,
                                                              tb_load_id_cg=tb_id_cg,
                                                              tb_load_week=week)
                if obj_hist_cg.exists():
                    obj_hist_cg = obj_hist_cg[0]
                    obj_hist_cg.tb_load_id_cg = tb_id_cg.tb_per_id_cg
                    obj_hist_cg.tb_load_id_eap = tb_id_eap
                    obj_hist_cg.tb_load_id_cl = tb_load_id_cl
                    obj_hist_cg.tb_load_id_level = tb_cargo_id_level
                    obj_hist_cg.tb_load_id_disc = tb_areas_id_disc
                    obj_hist_cg.tb_load_id_tipo = tb_custo_id_tipo
                    obj_hist_cg.tb_load_week = week
                    obj_hist_cg.tb_load_year = year
                    obj_hist_cg.tb_load_aloc = aloc
                    obj_hist_cg.tb_load_obs = observ

                else:
                    obj_hist_cg = TbLoadPersonWeek(tb_load_id_hist=obj_hist,
                                                  tb_load_id_cg=tb_id_cg,
                                                  tb_load_id_eap=tb_id_eap,
                                                  tb_load_id_cl=tb_load_id_cl,
                                                  tb_load_id_level=tb_cargo_id_level,
                                                  tb_load_id_disc=tb_areas_id_disc,
                                                  tb_load_id_tipo=tb_custo_id_tipo,
                                                  tb_load_week=week,
                                                  tb_load_year=year,
                                                  tb_load_aloc=aloc,
                                                  tb_load_obs=observ)
                    obj_hist_cg.save()