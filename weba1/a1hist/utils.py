from .models import *
from a1hub.models import TbServiceOrder, TbPerson
from intranet.models import TbAreas
from msys.models import Eap


def cadastro_log(id_projeto):
    tb_service_id_os = TbServiceOrder.objects.get(tb_so_id_os=id_projeto)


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


def objeto_get_data(obj_hist, id_nome,id_classificacao,id_nivel,id_disciplina,id_rh_ocv,data_ini,data_fim,year_ini,
                    year_fim,id_eap,observ,aloc):
    # Recupera dados únicos existentes no banco através do models.
    tb_custo_id_tipo = TbTipoCusto.objects.get(tb_tipo_id=id_rh_ocv)
    tb_cargo_id_level = TbCargoLevel.objects.get(tb_level_id=id_nivel)
    tb_id_eap = Eap.objects.get(id_eap=id_eap)
    tb_areas_id_disc = TbAreas.objects.get(tb_area_id=id_disciplina)

    # Percorre o ano e semana de acordo com o range de início e fim setado
    obj_cg = TbLoadPersonWeek.objects.filter(tb_load_id_hist=obj_hist)
    obj_tbd = TbLoadTbdWeek.objects.filter(tb_load_tbd_hist=obj_hist)

    for year in range(int(year_ini), int(year_fim) + 1):
        for week in range(int(data_ini), int(data_fim) + 1):
            if id_nome == 1:
                if obj_tbd.exists():
                    obj_tbd = obj_tbd[0]
                    obj_tbd.tb_load_tbd_name = id_nome
                    obj_tbd.tb_load_tbd_id_eap = tb_id_eap
                    obj_tbd.tb_load_tbd_id_cl = id_classificacao
                    obj_tbd.tb_load_tbd_id_level = tb_cargo_id_level
                    obj_tbd.tb_load_tbd_id_disc = tb_areas_id_disc
                    obj_tbd.tb_load_tbd_id_tipo = tb_custo_id_tipo
                    obj_tbd.tb_load_tbd_week = week
                    obj_tbd.tb_load_tbd_year = year
                    obj_tbd.tb_load_tbd_aloc = aloc
                    obj_tbd.tb_load_tbd_obs = observ

                else:
                    obj_tbd = TbLoadTbdWeek(tb_load_tbd_hist=obj_hist.tb_hist_id,
                                            tb_load_tbd_name=id_nome,
                                            tb_load_tbd_id_eap=tb_id_eap,
                                            tb_load_tbd_id_cl=id_classificacao,
                                            tb_load_tbd_id_level=tb_cargo_id_level,
                                            tb_load_tbd_id_disc=tb_areas_id_disc,
                                            tb_load_tbd_id_tipo=tb_custo_id_tipo,
                                            tb_load_tbd_week=week,
                                            tb_load_tbd_year=year,
                                            tb_load_tbd_aloc=aloc,
                                            tb_load_tbd_obs=observ)
                    obj_tbd.save()
            else:
                if obj_cg.exists():
                    obj_cg = obj_cg[0]
                    obj_cg.tb_load_id_cg = id_nome
                    obj_cg.tb_load_id_eap = tb_id_eap
                    obj_cg.tb_load_id_cl = id_classificacao
                    obj_cg.tb_load_id_level = tb_cargo_id_level
                    obj_cg.tb_load_id_disc = tb_areas_id_disc
                    obj_cg.tb_load_id_tipo = tb_custo_id_tipo
                    obj_cg.tb_load_week = week
                    obj_cg.tb_load_year = year
                    obj_cg.tb_load_aloc = aloc
                    obj_cg.tb_load_obs = observ

                else:
                    obj_cg = TbLoadPersonWeek(tb_load_id_hist=obj_hist.tb_hist_id,
                                              tb_load_id_cg=id_nome,
                                              tb_load_id_eap=tb_id_eap,
                                              tb_load_id_cl=id_classificacao,
                                              tb_load_id_level=tb_cargo_id_level,
                                              tb_load_id_disc=tb_areas_id_disc,
                                              tb_load_id_tipo=tb_custo_id_tipo,
                                              tb_load_week=week,
                                              tb_load_year=year,
                                              tb_load_aloc=aloc,
                                              tb_load_obs=observ)
                    obj_cg.save()