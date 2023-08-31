import json

from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .models import *
from .utils import get_distance_for_use_parameter
from a1hub.utils import create_path, zip_path
import pandas as pd
from time import sleep
import re
import shutil
import openpyxl
from .defines import *
from openpyxl.styles import Border, Side, Font, Alignment, PatternFill
from materials.models import TbMaterial


@shared_task(bind=True, name='eletrica.utils.cadastro_de_bobinas_plano_de_corte')
def cadastro_de_bobinas_plano_de_corte(self, Os, area, action, dict_request, debug=False):
    """
    Esta função percorre o modelo Excel de Plano de corte
    e cadastra os valores conforme a validação do preenchimento
    """
    # Cria lista de erros vazia
    dict_errors = {}
    list_error = []

    # Cria o celery recorder
    if not debug:
        progress = ProgressRecorder(cadastro_de_bobinas_plano_de_corte)
        progress.set_progress(1, 5, 'Verificando requisitos de geração...')
        sleep(1)

    try:
        # Busca a area e verifica se a TAG existe
        tb_area = TbArea.objects.filter(tb_area_nome=area, tb_area_id_os_p__tb_os_p_num=Os)

        # Verifica se não existe a Area
        if not tb_area.exists():
            list_error.append("Area não encontrada.")
            dict_errors['error'] = list_error
            return dict_errors
        else:
            tb_sub_area = TbSubArea.objects.filter(tb_sub_area_id_area__in=tb_area)

            # Verifica se não existe a SubArea
            if not tb_sub_area.exists():
                list_error.append("SubArea não encontrada.")
                dict_errors['error'] = list_error
                return dict_errors
            else:
                tb_equip_sub_area = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__in=tb_sub_area)

                # Verifica se não existe o equipamento na subarea
                if not tb_equip_sub_area.exists():
                    list_error.append("Equipamento da SubArea não encontrado.")
                    dict_errors['error'] = list_error
                    return dict_errors
                else:
                    tb_equipamento = TbEquipEletric.objects.filter(
                        tb_eq_ele_tag__in=[i.tb_eq_sub_area_tag for i in tb_equip_sub_area])

                    # Verifica se não existe o equipamento
                    if not tb_equipamento.exists():
                        list_error.append("Equipamento não encontrado.")
                        dict_errors['error'] = list_error
                        return dict_errors
                    else:
                        tb_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=tb_equipamento)

                        # Verifica se não existe a ligação
                        if not tb_equipamento.exists():
                            list_error.append("Ligação não encontrada.")
                            dict_errors['error'] = list_error
                            return dict_errors
                        else:
                            tb_lista_tag = TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=tb_ligacao)

                            # Verifica se não existe os cabos
                            if not tb_lista_tag.exists():
                                list_error.append("Cabos não encontrados.")
                                dict_errors['error'] = list_error
                                return dict_errors
                            else:
                                list_tags = [ObjTag.tb_lc_tags_tag_cabo for ObjTag in
                                             TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=tb_lista_tag)]

                                # Verifica se não existe a TAG
                                if not list_tags:
                                    list_error.append("TAG's não encontradas.")
                                    dict_errors['error'] = list_error
                                    return dict_errors

        if action != 'update':
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(2, 5, 'Verificando preenchimento do arquivo...')
                sleep(1)

            tb_rota = TbRotaPdms.objects.filter(tb_r_pdms_id_lig__in=tb_ligacao)

            # Verifica se não existe a Rota
            if not tb_rota.exists():
                list_error.append("Rotas não encontrada.")
                dict_errors['error'] = list_error
                return dict_errors
            else:
                tb_lista_tag = TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=[i.tb_r_pdms_id_lig for i in tb_rota])

                # Busca as Tag's com base na rota
                tb_lista_tag = [obj_tag.tb_lc_tags_tag_cabo
                        for obj_tag in TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=tb_lista_tag)
                        if obj_tag.tb_lc_tags_tag_cabo not in list_tags]

                # Junta as duas listas de TAG's de rotas e ligação sem rotas
                tb_lista_tag = tb_lista_tag + list_tags

                # Verifica se não existe a TAG
                if not tb_lista_tag:
                    list_error.append("TAG's não encontrada.")
                    dict_errors['error'] = list_error
                    return dict_errors

                # Deleta plano de corte antes de gerar novamente
                obj_del_plan = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id_area=tb_area[0].pk)
                obj_del_plan.delete()

                # Cria dataframe com base nos filtros
                df_plano_corte = pd.DataFrame([(obj_tag.tb_lc_tags_tag_cabo,
                                      TbIsol.objects.filter(tb_isol_material=obj_tag.tb_lc_tags_isol)[0].tb_isol_id,
                                      TbIsol.objects.filter(tb_isol_material=obj_tag.tb_lc_tags_isol)[0].tb_isol_material,
                                      TbListClasseIsol.objects.filter(tb_list_ci_desc=obj_tag.tb_lc_tags_class_isol.replace('.0', '').replace(' KV', '') + ' KV')[0].tb_list_ci_id,
                                      TbListClasseIsol.objects.filter(tb_list_ci_desc=obj_tag.tb_lc_tags_class_isol.replace('.0','').replace(' KV', '') + ' KV')[0].tb_list_ci_desc,
                                      obj_tag.tb_lc_tags_form_cabo,
                                      obj_tag.tb_lc_tags_sec_calc,
                                      TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2=obj_tag.tb_lc_tags_sec_calc)[0].pk,
                                      '-',
                                      '-',
                                      obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                                      get_distance_for_use_parameter(obj_list_cabos.tb_lista_cabos_id_lig),
                                                TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                               obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                               tb_tc_f_id_os__tb_os_p_num=Os)[
                                                    0].tb_tc_f_folga/100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                                                       obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                                                       tb_tc_f_id_os__tb_os_p_num=Os) else 0,
                                      False, '-', 0)
                                      for obj_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo__in=tb_lista_tag)
                                      for obj_list_cabos in TbListaCabos.objects.filter(tb_lista_cabos_id=obj_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)])

                # Adiciona nome as colunas do Dataframe
                df_plano_corte.columns = ['CIRCUITO', 'TIPO', 'TIPO_DESC', 'CL. ISOLAÇÃO', 'CL_ISOL_DESC', 'FORMAÇÃO',
                                          'SEÇÃO (mm²)', 'ID_SECAO', 'VEIAS', 'CÓDIGO', 'ORIGEM', 'COMP. (m)', 'FOLGA', 'TACHADO', 'NOTAS', 'REV']

        else:
            # Lê a lista de dicionarios do plano de corte como dataframe
            df_plano_corte = pd.DataFrame([i for i in dict_request])

            # Renomeia as colunas do dataframe
            df_plano_corte.rename(
                columns={'bobina_name': 'NAME_FRONT_BOBINA', 'id_bobina_plan': 'ID_BOBINA_PLAN', 'info_cabo': 'DICT_BOBINA', 'tag_cabo': 'CIRCUITO',
                         'comp_cabo': 'COMP. (m)'}, inplace=True)

            # Remove as vírgulas e converte para float
            df_plano_corte['COMP. (m)'] = df_plano_corte['COMP. (m)'].str.replace(',', '.').astype(float)

            # Percorre agrupamento de dataframe para remover cabos movidos de bobinas
            for id_bobina, circuito in df_plano_corte.groupby('ID_BOBINA_PLAN')['CIRCUITO', 'NAME_FRONT_BOBINA']:
                seach_items_delete = TbPlanoDeCorteCabos.objects.filter(
                    tb_plano_corte_cabos_id_bobina=id_bobina).exclude(
                    tb_plano_corte_cabos_desc__in=circuito['CIRCUITO'].tolist())

                # Se o cabo não existe mais na bobina, registra o histórico e deleta
                if seach_items_delete.exists():
                    for i in seach_items_delete:
                        obj_lixeira = TbPlanoDeCorteCabosLixeira.objects.filter(
                            tb_plano_corte_cabos_id_bobina=i.tb_plano_corte_cabos_id_bobina,
                            tb_plano_corte_cabos_desc=i.tb_plano_corte_cabos_desc)
                        if not obj_lixeira.exists():
                            # Registra o histórico de exclusão do cabo
                            obj_lixeira = TbPlanoDeCorteCabosLixeira(
                                tb_plano_corte_cabos_id_bobina=i.tb_plano_corte_cabos_id_bobina,
                                tb_plano_corte_cabos_desc=i.tb_plano_corte_cabos_desc,
                                tb_plano_corte_cabos_comp = i.tb_plano_corte_cabos_comp,
                                tb_plano_corte_cabos_status = i.tb_plano_corte_cabos_status,
                                tb_plano_corte_cabos_rev = i.tb_plano_corte_cabos_rev)
                            obj_lixeira.save()

                    seach_items_delete.delete()

                for tag in circuito['CIRCUITO'].tolist():
                    find_new_tag = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=id_bobina,
                                                                      tb_plano_corte_cabos_desc=tag)
                    if not find_new_tag.exists():
                        # Registra o novo cabo
                        obj_new_tag = TbPlanoDeCorteCabos(
                            tb_plano_corte_cabos_id_bobina=TbPlanoDeCorteArea.objects.filter(pk=id_bobina)[0],
                            tb_plano_corte_cabos_desc=tag,
                            tb_plano_corte_cabos_comp=df_plano_corte.loc[df_plano_corte['CIRCUITO'] == tag],
                            tb_plano_corte_cabos_status=find_new_tag.tb_plano_corte_cabos_status,
                            tb_plano_corte_cabos_rev=0)
                        obj_new_tag.save()

            # Cria dataframe auxiliar com base na tag da lixeira
            df_aux_bobina_exclude = pd.DataFrame([(
                           f'BOBINA: {tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_bobina_name}',
                           tag.tb_plano_corte_cabos_id_bobina.pk,
                           str(tag.tb_plano_corte_cabos_id_bobina.pk),
                           tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_comprimento,
                           tag.tb_plano_corte_cabos_desc,
                           tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_id,
                           tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_material,
                           tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.pk,
                           tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.tb_list_ci_desc,
                           tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
                           tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2,
                           tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.pk,
                           '-',
                           '-',
                           obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                           TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                          obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                          tb_tc_f_id_os__tb_os_p_num=Os)[
                               0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                                        obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                                        tb_tc_f_id_os__tb_os_p_num=Os) else 0,

                           True, '-', 0)
                          for tag in TbPlanoDeCorteCabosLixeira.objects.filter(tb_plano_corte_cabos_id_bobina__tb_plano_corte_id_area=tb_area[0].pk)
                          for obj_list_cabos_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=tag.tb_plano_corte_cabos_desc)
                          for obj_list_cabos in TbListaCabos.objects.filter(tb_lista_cabos_id=obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)
            ], columns=['NAME_FRONT_BOBINA', 'ID_BOBINA_PLAN', 'DICT_BOBINA', 'COMP. (m)',
                                      'CIRCUITO', 'TIPO', 'TIPO_DESC', 'CL. ISOLAÇÃO', 'CL_ISOL_DESC',
                                      'FORMAÇÃO', 'SEÇÃO (mm²)', 'ID_SECAO', 'VEIAS', 'CÓDIGO', 'ORIGEM', 'FOLGA', 'TACHADO', 'NOTAS', 'REV'])

            # Cria dataframe auxiliar com base na tag do cabo
            df_aux_bobina = pd.DataFrame([(obj_tag.tb_plano_corte_cabos_id_bobina.pk,
                                           obj_tag.tb_plano_corte_cabos_desc,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_id,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_isol.tb_isol_material,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.pk,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_class_isol.tb_list_ci_desc,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_formacao,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2,
                                           obj_tag.tb_plano_corte_cabos_id_bobina.tb_plano_corte_id_sec.pk,
                                           '-',
                                           '-',
                                           obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_orig_eq_ele.tb_eq_ele_tag,
                                           TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                          obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                          tb_tc_f_id_os__tb_os_p_num=Os)[
                                               0].tb_tc_f_folga / 100 if TbTipoCaboFolga.objects.filter(tb_tc_f_id_tc=
                                                                                                        obj_list_cabos.tb_lista_cabos_id_lig.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc,
                                                                                                        tb_tc_f_id_os__tb_os_p_num=Os) else 0,

                                           False, '-', 0)
                                          for index, tag in df_plano_corte[['CIRCUITO', 'ID_BOBINA_PLAN']].iterrows()
                                          for obj_tag in TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_desc=tag['CIRCUITO'], tb_plano_corte_cabos_id_bobina=tag['ID_BOBINA_PLAN'])
                                          for obj_list_cabos_tag in TbListaCabosTags.objects.filter(tb_lc_tags_tag_cabo=obj_tag.tb_plano_corte_cabos_desc)
                                          for obj_list_cabos in TbListaCabos.objects.filter(tb_lista_cabos_id=obj_list_cabos_tag.tb_lc_tags_id_lc.tb_lista_cabos_id)
                                          ], columns=['ID_BOBINA_PLAN', 'CIRCUITO', 'TIPO', 'TIPO_DESC', 'CL. ISOLAÇÃO', 'CL_ISOL_DESC',
                                                      'FORMAÇÃO', 'SEÇÃO (mm²)', 'ID_SECAO', 'VEIAS', 'CÓDIGO', 'ORIGEM', 'FOLGA', 'TACHADO', 'NOTAS', 'REV'])

            # Converte as colunas 'CIRCUITO' e 'ID_BOBINA_PLAN' para strings
            df_plano_corte['CIRCUITO'] = df_plano_corte['CIRCUITO'].astype(str)
            df_plano_corte['ID_BOBINA_PLAN'] = df_plano_corte['ID_BOBINA_PLAN'].astype(str)

            df_aux_bobina['CIRCUITO'] = df_aux_bobina['CIRCUITO'].astype(str)
            df_aux_bobina['ID_BOBINA_PLAN'] = df_aux_bobina['ID_BOBINA_PLAN'].astype(str)

            # Junta os dois DataFrames(plano atual com info auxiliar)
            # através das colunas correspondentes (tag do cabo)
            df_plano_corte = pd.merge(df_plano_corte, df_aux_bobina, on=['CIRCUITO', 'ID_BOBINA_PLAN'], how='left')

            # Concatena os dataframes exibindo o histórico de exclusão
            df_plano_corte = pd.concat([df_plano_corte, df_aux_bobina_exclude], ignore_index=True)

            # Preencher os valores NaN em "CIRCUITO" com o valor correspondente
            for idx, row in df_plano_corte.iterrows():
                if row.isna().any():
                    obj_bobina = TbPlanoDeCorteArea.objects.filter(tb_plano_corte_id=row['ID_BOBINA_PLAN'])[0]
                    df_plano_corte.at[idx, "TIPO"] = obj_bobina.tb_plano_corte_id_isol.tb_isol_id
                    df_plano_corte.at[idx, "TIPO_DESC"] = obj_bobina.tb_plano_corte_id_isol.tb_isol_material
                    df_plano_corte.at[idx, "CL. ISOLAÇÃO"] = obj_bobina.tb_plano_corte_id_class_isol.pk
                    df_plano_corte.at[idx, "CL_ISOL_DESC"] = obj_bobina.tb_plano_corte_id_class_isol.tb_list_ci_desc
                    df_plano_corte.at[idx, "FORMAÇÃO"] = obj_bobina.tb_plano_corte_formacao
                    df_plano_corte.at[idx, "SEÇÃO (mm²)"] = obj_bobina.tb_plano_corte_id_sec.tb_sec_nc_mm2
                    df_plano_corte.at[idx, "ID_SECAO"] = obj_bobina.tb_plano_corte_id_sec.pk
                    df_plano_corte.at[idx, "VEIAS"] = '-'
                    df_plano_corte.at[idx, "CÓDIGO"] = '-'
                    df_plano_corte.at[idx, "TACHADO"] = False
                    df_plano_corte.at[idx, "CONTROLE"] = True

            if 'CONTROLE' in df_plano_corte.columns:
                # Remove as linhas onde 'CONTROLE' é True
                df_plano_corte = df_plano_corte.drop(df_plano_corte[df_plano_corte['CONTROLE'] == True].index)

                # Remove a coluna 'CONTROLE'
                df_plano_corte = df_plano_corte.drop('CONTROLE', axis=1)

        # Percorre o Dataframe buscando as Bobinas compativeis
        for index, row in df_plano_corte.iterrows():
            td_bobina = TbBobinas.objects.filter(tb_bobinas_id_class_isol=row['CL. ISOLAÇÃO'],
                                     tb_bobinas_id_isol=row['TIPO'],
                                     tb_bobinas_id_sec=row['ID_SECAO'],
                                     tb_bobinas_formacao=row['FORMAÇÃO'])

            # Verifica se a bobina não existe
            if not td_bobina.exists():
                erro = f"Configuração de bobina (Isol.: '{row['TIPO_DESC']}' | Cl. Isol.:'{row['CL_ISOL_DESC']}' | Form.:'{row['FORMAÇÃO']}' | Seção:'{row['SEÇÃO (mm²)']}') para o cabo ('{row['CIRCUITO']}') não encontrada. \n"
                list_error.append(erro)
                df_plano_corte.at[index, 'ID_BOBINA'] = None
                df_plano_corte.at[index, 'COMP_BOBINA'] = None
            else:
                # Busca a folga com base na OS
                df_plano_corte.at[index, 'ID_BOBINA'] = td_bobina[0].tb_bobinas_id
                df_plano_corte.at[index, 'ID_BOBINA'] = td_bobina[0].tb_bobinas_id
                df_plano_corte.at[index, 'COMP_BOBINA'] = td_bobina[0].tb_bobinas_comprimento
                df_plano_corte.at[index, 'CÓDIGO'] = td_bobina[0].tb_bobinas_coda1
                df_plano_corte.at[index, 'VEIAS'] = get_colors_cables_a1mat(td_bobina[0].tb_bobinas_coda1)

        index_bobina = 0
        current_bobina = None
        soma_total = 0
        df_aux = pd.DataFrame()

        # Ordena o dataframe com base nas colunas ['TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)']
        if action != 'update':
            df_plano_corte = df_plano_corte.sort_values(by=['TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)'])
        else:
            df_plano_corte = df_plano_corte.sort_values(by=['NAME_FRONT_BOBINA', 'TIPO', 'CL. ISOLAÇÃO', 'FORMAÇÃO', 'SEÇÃO (mm²)'])

        # Removendo linhas com valores NaN
        df_plano_corte = df_plano_corte.dropna()

        # Redefine os índices do DataFrame após a remoção
        df_plano_corte.reset_index(drop=True, inplace=True)

        # Atualiza o valor do comprimento conforme a folga
        # df_plano_corte['COMP. (m)'] = [row['COMP. (m)'] + (row['COMP. (m)'] * row['FOLGA']) for index, row in df_plano_corte.iterrows()]

        # Iterar pelas linhas do dataframe
        for index, row in df_plano_corte.iterrows():
            if row['COMP. (m)'] > (row['COMP_BOBINA'] + (row['COMP_BOBINA'] * row['FOLGA'])):
                erro = f'Limite da bobina ({row["COMP_BOBINA"]} m) excedido para o cabo - ({row["CIRCUITO"]} | {row["COMP. (m)"]} m)'
                list_error.append(erro)
            else:
                control_compare = row['ID_BOBINA_PLAN'] if action == 'update' else row['ID_BOBINA']
                # Incrementa o index da bobina
                if current_bobina != control_compare:
                    # Inicia nova bobina
                    index_bobina += 1
                    current_bobina = row['ID_BOBINA_PLAN'] if action == 'update' else row['ID_BOBINA']
                    soma_total = 0
                    folga_total = 0
                # Verifica se a soma é menor ou igual a COMP_BOBINA
                if soma_total + row['COMP. (m)'] <= (row['COMP_BOBINA'] + (row['COMP_BOBINA'] * row['FOLGA'])):
                    if not row['TACHADO']:
                        soma_total += row['COMP. (m)']
                        folga_total += row['COMP. (m)'] * row['FOLGA']
                else:
                    # Se a soma for maior que COMP_BOBINA, cria um novo NAME_BOBINA
                    index_bobina += 1
                    current_bobina = row['NAME_FRONT_BOBINA'] if action == 'update' else row['ID_BOBINA']
                    soma_total = row['COMP. (m)']
                    folga_total = row['COMP. (m)'] * row['FOLGA']
                # Define o novo 'NAME_BOBINA' e a soma_total na nova coluna 'TOTAL'
                name = f'{area}-{str(index_bobina).zfill(3)}'
                row['FOLGA'] = folga_total
                row['TOTAL'] = soma_total
                row['NAME_BOBINA'] = row['NAME_FRONT_BOBINA'].split('BOBINA: ')[1] if action == 'update' else name
                df_aux = df_aux.append(row)

        # Iterar pelas linhas do dataframe
        for index, row in df_aux.iterrows():
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(3 + (index / len(df_plano_corte.index)), 5,
                                      'Salvando cadastros - ' + str(index) + ' de ' + str(
                                          len(df_plano_corte.index)))

            # Pega o maior valor para o agrupamento com base no nome da bobina
            name_bobina = row['NAME_BOBINA']
            group_df = df_aux[df_aux['NAME_BOBINA'] == name_bobina]
            max_value = group_df['TOTAL'].max()

            # Registra os dados no banco
            register_datas_plano_de_corte_in_db(row, max_value, name_bobina, tb_area, list_error)

        # Formata dataframe e valores de acordo com o template
        df_format = formatar_dataframe_plano_de_corte(df_aux, area)

        # Cria pasta temporária
        temp = create_path()

        # Caminho do template excel
        pasta_atual = r'C:\A1fer\htdocs\a1ferramentas\templates\eletrica\template_plano_de_corte.xlsx'

        # Copia o arquivo template para a nova pasta
        excel_new_file = os.path.join(temp, 'template_plano_de_corte.xlsx')
        shutil.copy(pasta_atual, excel_new_file)

        # Carrega o arquivo Excel com o openpyxl
        wb = openpyxl.load_workbook(excel_new_file)

        # Escolhe a planilha 'BOBINA' ou criar uma nova se não existir
        sheet_name = 'BOBINAS'

        # Seleciona a planilha para escrever os dados
        sheet = wb[sheet_name]

        # Escreve o DataFrame no Excel a partir da célula B12
        start_row = 12
        start_col = 2
        for r_idx, row in enumerate(df_format.values):
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(4 + (r_idx / len(df_format.index)), 5,
                                      'Preenchendo linhas - ' + str(r_idx) + ' de ' + str(len(df_format.index)))
            for c_idx, value in enumerate(row[:-1]):
                cell = sheet.cell(row=r_idx + start_row, column=c_idx + start_col, value=value)

                # Centralizar o texto nas células
                cell.alignment = Alignment(horizontal='center', vertical='center')

                # Definir a altura de todas as linhas para 16,5
                sheet.row_dimensions[cell.row].height = 16.5

                if 'True' in str(row):  # Verifica se o valor da coluna 'TACHADO' é True
                    # Adicionar bordas às células
                    cell.border = Border(left=Side(style='thin'),
                                         right=Side(style='thin'),
                                         top=Side(style='thin'),
                                         bottom=Side(style='thin'))

                    # Define a fonte para Arial tamanho 8 e tacha a célula
                    cell.font = Font(name='Arial', size=8, bold=False, strikethrough=True)
                else:
                    # Verifica e pinta a linha de amarelo
                    if "BOBINA" in str(row):
                        yellow_fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
                        cell.fill = yellow_fill

                        # Define a fonte para Arial tamanho 12 e em negrito
                        cell.font = Font(name='Arial', size=12, bold=True)

                        # Adiciona as bordas apropriadas
                        border_style = "thin"
                        left_border = Side(border_style=border_style)
                        right_border = Side(border_style=border_style)
                        top_border = Side(border_style=border_style)
                        bottom_border = Side(border_style=border_style)

                        # Identifica se é a primeira célula na linha
                        if c_idx == 0:
                            cell.border = Border(left=left_border, top=top_border, bottom=bottom_border)

                        # Identifica se é a última na linha
                        elif c_idx == 10:
                            cell.border = Border(right=right_border, top=top_border, bottom=bottom_border)

                        # Célula intermediária na linha
                        else:
                            cell.border = Border(top=top_border, bottom=bottom_border)

                    elif "TOTAL" in str(row) or "FOLGA" in str(row):
                        # Definir a fonte para Arial tamanho 8
                        cell.font = Font(name='Arial', size=8, bold=True)

                        # Identifica se é a penúltima ou última célula da linha
                        if c_idx in [7, 8, 9, 10]:
                            # Adicionar bordas às células
                            cell.border = Border(left=Side(style='thin'),
                                                 right=Side(style='thin'),
                                                 top=Side(style='thin'),
                                                 bottom=Side(style='thin'))
                        else:
                            cell.border = None

                    # Verifica se a célula está vazia e adicionar bordas em todos os cantos
                    elif not all(elem == '' for elem in row):
                        # Adicionar bordas às células
                        cell.border = Border(left=Side(style='thin'),
                                             right=Side(style='thin'),
                                             top=Side(style='thin'),
                                             bottom=Side(style='thin'))

                        # Definir a fonte para Arial tamanho 8
                        cell.font = Font(name='Arial', size=8, bold=False)

                    else:
                        cell.border = None

        # Seleciona onde a area de exibição termina
        sheet.print_area = "A1:M" + str(sheet.max_row)

        # Salva as alterações no arquivo
        wb.save(excel_new_file)

        name_file = os.path.join(temp, 'Lista de errros encontrados.txt')

        for erro in list_error:
            with open(name_file, "a") as arquivo:
                arquivo.write(erro + '\n')

        zip_file = zip_path(temp)

        return {'info': [zip_file, 'Êxito na geração de cabos. Fazendo download do arquivo...', list_error]}


    except Exception as e:
        return {'error': f"Falha na geração do plano de corte. Erro: {str(e)}"}


def formatar_dataframe_plano_de_corte(df, area):
    """
    Funca
    """
    df_resultado = pd.DataFrame()
    current_bobina = None
    soma_total = 0
    comp_folga = 0

    # Percorre cada linha do DataFrame
    for index, row in df.iterrows():
        if current_bobina != row['NAME_BOBINA']:
            # Adiciona linha de total da bobina anterior (se existir)
            if current_bobina is not None:
                df_resultado = df_resultado.append({
                    'CIRCUITO': '',
                    'TIPO': '',
                    'CL. ISOLAÇÃO': '',
                    'FORMAÇÃO': '',
                    'SEÇÃO (mm²)': '',
                    'VEIAS': '',
                    'ORIGEM': '',
                    'CÓDIGO': 'FOLGA',
                    'COMP. (m)': comp_folga,
                    'NOTAS': row['NOTAS'],
                    'REV.': row['REV'],
                    'TACHADO': '',
                }, ignore_index=True)

                df_resultado = df_resultado.append({
                    'CIRCUITO': '',
                    'TIPO': '',
                    'CL. ISOLAÇÃO': '',
                    'FORMAÇÃO': '',
                    'SEÇÃO (mm²)': '',
                    'VEIAS': '',
                    'ORIGEM': '',
                    'CÓDIGO': 'TOTAL',
                    'COMP. (m)': soma_total + comp_folga,
                    'NOTAS': row['NOTAS'],
                    'REV.': row['REV'],
                    'TACHADO': '',
                }, ignore_index=True)

                df_resultado = df_resultado.append({
                    'CIRCUITO': '',
                    'TIPO': '',
                    'CL. ISOLAÇÃO': '',
                    'FORMAÇÃO': '',
                    'SEÇÃO (mm²)': '',
                    'VEIAS': '',
                    'ORIGEM': '',
                    'CÓDIGO': '',
                    'COMP. (m)': '',
                    'NOTAS': '',
                    'REV.': '',
                    'TACHADO': '',
                }, ignore_index=True)

            # Iniciar nova bobina
            current_bobina = row['NAME_BOBINA']
            comp_folga = 0

            df_resultado = df_resultado.append({
                'CIRCUITO': f'BOBINA: {row["NAME_BOBINA"]}',
                'TIPO': '',
                'CL. ISOLAÇÃO': '',
                'FORMAÇÃO': '',
                'SEÇÃO (mm²)': '',
                'VEIAS': '',
                'ORIGEM': '',
                'CÓDIGO': '',
                'COMP. (m)': '',
                'NOTAS': '',
                'REV.': '',
                'TACHADO': row['TACHADO'],
            }, ignore_index=True)

        current_bobina = row['NAME_BOBINA']
        name_bobina = row['NAME_BOBINA']
        group_df = df[df['NAME_BOBINA'] == name_bobina]
        soma_total = group_df['TOTAL'].max() if group_df['TACHADO'].any() else row['TOTAL']

        if row['TACHADO']:
            comp_folga += row['COMP. (m)']
            row['COMP. (m)'] = 0
        else:
            comp_folga = row['FOLGA']

        # Adiciona a cabo a bobina
        df_resultado = df_resultado.append({
            'CIRCUITO': row['CIRCUITO'],
            'TIPO': row['TIPO'],
            'CL. ISOLAÇÃO': row['CL. ISOLAÇÃO'],
            'FORMAÇÃO': row['FORMAÇÃO'],
            'SEÇÃO (mm²)': row['SEÇÃO (mm²)'],
            'VEIAS': row['VEIAS'],
            'ORIGEM': row['ORIGEM'],
            'CÓDIGO': row['CÓDIGO'],
            'COMP. (m)': row['COMP. (m)'],
            'NOTAS': row['NOTAS'],
            'REV.': row['REV'],
            'TACHADO': row['TACHADO'],
        }, ignore_index=True)

    # Adiciona linha de flga da última bobina
    df_resultado = df_resultado.append({
        'CIRCUITO': '',
        'TIPO': '',
        'CL. ISOLAÇÃO': '',
        'FORMAÇÃO': '',
        'SEÇÃO (mm²)': '',
        'VEIAS': '',
        'ORIGEM': '',
        'CÓDIGO': 'FOLGA',
        'COMP. (m)': comp_folga,
        'NOTAS': row['NOTAS'],
        'REV.': row['REV'],
        'TACHADO': '',
    }, ignore_index=True)

    # Adiciona linha de total da última bobina
    df_resultado = df_resultado.append({
        'CIRCUITO': '',
        'TIPO': '',
        'CL. ISOLAÇÃO': '',
        'FORMAÇÃO': '',
        'SEÇÃO (mm²)': '',
        'VEIAS': '',
        'ORIGEM': '',
        'CÓDIGO': 'TOTAL',
        'COMP. (m)': soma_total + comp_folga,
        'NOTAS': row['NOTAS'],
        'REV.': row['REV'],
        'TACHADO': '',
    }, ignore_index=True)

    # Preenche tipo de isolação
    df_resultado['TIPO'] = [TbIsol.objects.filter(tb_isol_id=i)[0].tb_isol_material if i != '' else ''
                            for i in df_resultado['TIPO']]

    # Preenche classe de isolação
    df_resultado['CL. ISOLAÇÃO'] = [TbListClasseIsol.objects.filter(tb_list_ci_id=i)[0].tb_list_ci_desc if i != '' else ''
                                    for i in df_resultado['CL. ISOLAÇÃO']]

    return df_resultado


def register_datas_plano_de_corte_in_db(row, soma_total, name, tb_area, list_error):
    ObjClassIsol = TbListClasseIsol.objects.get(pk=row['CL. ISOLAÇÃO'])
    ObjIsol = TbIsol.objects.get(pk=row['TIPO'])
    ObjSecao = TbSecaoNominalCabos.objects.get(pk=row['ID_SECAO'])
    ObjTbBobina = TbBobinas.objects.get(pk=row['ID_BOBINA'])

    # Verifica se o plano de corte existe
    search_if_plan_corte_exists = TbPlanoDeCorteArea.objects.filter(
        tb_plano_corte_id_area=tb_area[0].pk,
        tb_plano_corte_id_class_isol=ObjClassIsol,
        tb_plano_corte_id_isol=ObjIsol,
        tb_plano_corte_id_sec=ObjSecao,
        tb_plano_corte_bobina_name=name,
        tb_plano_corte_formacao=row['FORMAÇÃO'],
        tb_plano_corte_id_bobina=ObjTbBobina)

    if search_if_plan_corte_exists.exists():
        ObjPlanoDeCorte = search_if_plan_corte_exists[0]
        ObjPlanoDeCorte.tb_plano_corte_id_area = tb_area[0]
        ObjPlanoDeCorte.tb_plano_corte_id_class_isol = ObjClassIsol
        ObjPlanoDeCorte.tb_plano_corte_id_isol = ObjIsol
        ObjPlanoDeCorte.tb_plano_corte_id_sec = ObjSecao
        ObjPlanoDeCorte.tb_plano_corte_bobina_name = name
        ObjPlanoDeCorte.tb_plano_corte_formacao = row['FORMAÇÃO']
        ObjPlanoDeCorte.tb_plano_corte_comprimento = soma_total
        ObjPlanoDeCorte.tb_plano_corte_id_bobina = ObjTbBobina
        ObjPlanoDeCorte.save()

    else:
        ObjPlanoDeCorte = TbPlanoDeCorteArea(tb_plano_corte_id_area=tb_area[0],
                                             tb_plano_corte_id_class_isol=ObjClassIsol,
                                             tb_plano_corte_id_isol=ObjIsol,
                                             tb_plano_corte_id_sec=ObjSecao,
                                             tb_plano_corte_bobina_name=name,
                                             tb_plano_corte_formacao=row['FORMAÇÃO'],
                                             tb_plano_corte_comprimento=soma_total,
                                             tb_plano_corte_id_bobina=ObjTbBobina)

        ObjPlanoDeCorte.save()

    # Verifica se o cabo existe na bobina
    search_if_cabo_exists = TbPlanoDeCorteCabos.objects.filter(tb_plano_corte_cabos_id_bobina=ObjPlanoDeCorte.pk,
                                                               tb_plano_corte_cabos_desc=row['CIRCUITO'])

    # Caso o cabo exista atualiza o plano de corte, se não cadastra
    if search_if_cabo_exists.exists():
        obj_cabo = search_if_cabo_exists[0]

        # Verifica tipo de status: se LIVRE atualiza, se não sobe a revisão
        if obj_cabo.tb_plano_corte_cabos_status == 'LIVRE':
            obj_cabo.tb_plano_corte_cabos_id_bobina = ObjPlanoDeCorte
            obj_cabo.tb_plano_corte_cabos_desc = row['CIRCUITO']
            obj_cabo.tb_plano_corte_cabos_comp = row['COMP. (m)']
            obj_cabo.tb_plano_corte_cabos_status = obj_cabo.tb_plano_corte_cabos_status
            obj_cabo.tb_plano_corte_cabos_rev = obj_cabo.tb_plano_corte_cabos_rev

        else:
            obj_cabo = TbPlanoDeCorteCabos(tb_plano_corte_cabos_id_bobina=ObjPlanoDeCorte,
                                           tb_plano_corte_cabos_desc=row['CIRCUITO'],
                                           tb_plano_corte_cabos_comp=row['COMP. (m)'],
                                           tb_plano_corte_cabos_status=obj_cabo.tb_plano_corte_cabos_status,
                                           tb_plano_corte_cabos_rev=obj_cabo.tb_plano_corte_cabos_rev + 1)
        obj_cabo.save()

    else:
        obj_cabo = TbPlanoDeCorteCabos(tb_plano_corte_cabos_id_bobina=ObjPlanoDeCorte,
                                       tb_plano_corte_cabos_desc=row['CIRCUITO'],
                                       tb_plano_corte_cabos_comp=row['COMP. (m)'],
                                       tb_plano_corte_cabos_status='LIVRE',
                                       tb_plano_corte_cabos_rev=0)
        obj_cabo.save()


def get_colors_cables_a1mat(code):
    """
    Busca a cor conforme o código do cabo
    """
    textos_entre_parenteses = ''
    try:
        df = pd.DataFrame([(i.material_long_desc)
                       for i in TbMaterial.objects.filter(material_code=code)])[0]
    except:
        return ''

    # Percorre as linhas do DataFrame
    for _, texto in df.iteritems():
        # Verifica se o texto contém 'VEIA COLORIDA' ou 'VEIAS COLORIDAS'
        if 'VEIA COLORIDA' in texto:
            # Busca o texto entre parênteses usando a expressão regular
            matches = re.findall(r'VEIA COLORIDA \((.*?)\)', texto)
            if not matches:
                matches = re.findall(r'VEIA COLORIDA  \((.*?)\)', texto)

            # Adiciona o texto encontrado ao conjunto
            textos_entre_parenteses = matches[0]

        elif 'VEIAS COLORIDAS' in texto:
            # Busca o texto entre parênteses usando a expressão regular
            matches = re.findall(r'VEIAS COLORIDAS \((.*?)\)', texto)
            if matches:
                # Adiciona o texto encontrado ao conjunto
                textos_entre_parenteses = matches[0]
        break

    if textos_entre_parenteses == '':
        return ''
    else:
        # Verificar se o texto contém "CONDUTOR EM"
        if re.search(r'\b\d+(?:\.\º)?\s*(?:CONDUTOR(?:\s+EM)?)\s*', textos_entre_parenteses):
            # Usa o primeiro padrão para remover "CONDUTOR EM"
            pattern = r'\b\d+(?:\.\º)?\s*(?:CONDUTOR(?:\s+EM)?)\s*'

        else:
            # Usa o segundo padrão para remover apenas "CONDUTOR"
            pattern = r'\b\d+(?:\º)?\s*(?:CONDUTOR(?:\s+EM)?)\s*'

        # Substituir os condutores por uma string vazia
        cleaned_text = re.sub(pattern, '', textos_entre_parenteses)
        cleaned_text = cleaned_text[1:] if cleaned_text[0] == ' ' else cleaned_text
        cleaned_text = cleaned_text.replace('AZUL CLARO', 'AZUL-CLARO')
        cleaned_text = cleaned_text.replace('MARRON', 'MARROM')
        cleaned_text = cleaned_text.replace('VERMELHO', 'VERMELHA')

        cores = cleaned_text.split(',')

        # Substituir cada cor pela sua sigla no dicionário
        for i, cor in enumerate(cores):
            for c, sigla in dict_color_plan_corte.items():
                cor = cor.replace(c, sigla)
            cores[i] = cor.strip()

        # Une as cores novamente em uma única string usando ', ' como separador
        texto_formatado = ', '.join(cores)
        texto_formatado = texto_formatado.replace('E', 'e')

        return texto_formatado