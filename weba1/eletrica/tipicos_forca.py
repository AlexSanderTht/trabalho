from .models import *
import pandas as pd
import os
from .materiais_elet import *
from time import sleep
from eletrica.add_classificacao_dte import funcao_cad_processa_dwg_acessorios, funcao_cad_processa_dwg_motor, funcao_cad_processa_dwg_pela_planta, funcao_exibe_tipico_acessorio, funcao_exibe_tipicos_motores, funcao_aux_cad_insere_dados_materiais_motores, funcao_exibe_tag_acess, funcao_exibe_tipicos_docs, funcao_exibe_tipicos_acessorios_motores, funcao_verificacao_equip, funcao_verificacao_acess, codigo_motor_ajuste_cabos, codigo_acessorios_ajuste_cabos, funcao_cad_processa_dwg_derivacoes, funcao_cad_processa_dwg_indices
import win32com.client
from eletrica.tipicos import CadControl
from eletrica.add_a1_pro2 import funcao_aux_deletar_arquivos_bak, funcao_aux_inserir_dados_autocad
from a1hub.utils import create_path, zip_path
from collections import defaultdict
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .tipicos import copy_block

def cadastrar_tipicos(dict_request, osnum):
    lista_tipicos = []
    lista_completa_acessorios = []
    codigo_tipico = dict_request['codigo_tip']
    os_projeto = TbOsProjeto.objects.get(tb_os_p_num=dict_request['os']).pk
    area_projeto = TbArea.objects.get(tb_area_id_os_p=os_projeto,
                                      tb_area_nome=dict_request['area']).pk
    teste_lista_cabos = TbRevListaCabos.objects.filter(tb_rev_lc_id_os=os_projeto,
                                                            tb_rev_lc_id_area=area_projeto,
                                                            tb_rev_lc_destino=dict_request['motores'][0],
                                                            tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES').order_by('-tb_rev_lc_rev_consolidado').first()
    if teste_lista_cabos is None:
        return {'status': 'error',
                'desc_status': 'Favor consolidar lista de cabos antes de continuar!',
                'tipicos': [],
                'tipicos_acessorios': [],
                'mensagem_erros': [],
                'lista_equipamentos': [],
                'lista_equipamentos_acessorios': []}
    mensagem_erros = []
    motores_erros = []
    equipamento_com_acessorios = []
    erro_cadastro = False
    if codigo_tipico[3] == 'P':
        erro, mensagem_erro, lista_para_cadastrar = funcao_verificacao_equip(dict_request['motores'], dict_request['os'], area_projeto)
        if erro == True:
            dict_request['motores'] = lista_para_cadastrar
            mensagem_erros.append(mensagem_erro)
    for motor in dict_request['motores']:
        try:
            try:
                infra = confere_tipo_infra_carga(osnum, motor)
                if infra == 'LEITO' and codigo_tipico[3] in ['B', 'F', 'P']:
                    mensagem_erros.append(f'{motor} não está configurado como leito na Lista de Cabos\n')
                    continue
                if infra == 'ELETRODUTO' and codigo_tipico[3] in ['S', 'L']:
                    mensagem_erros.append(f'{motor} não está configurado como leito na Lista de Cabos\n')
                    continue
            except Exception as e:
                pass
            lista_caracteres = []

            tipico_acessorios = []
            # BUSCA PELO CARACTERE DO DIAMENTRO DO ELETRODUTO
            cabo_equip = TbRevListaCabos.objects.filter(tb_rev_lc_id_os=os_projeto,
                                                            tb_rev_lc_id_area=area_projeto,
                                                            tb_rev_lc_destino=motor,
                                                            tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES').order_by('-tb_rev_lc_rev_consolidado').first()
            formacao_cabo = cabo_equip.tb_rev_lc_formacao
            str_secao_cabo = cabo_equip.tb_rev_lc_secao
            if "," in str_secao_cabo:
                str_secao_cabo = str_secao_cabo.replace(',', '.')
            secao_cabo = float(str_secao_cabo)
            id_eletroduto = TbTipicosForcaDimencionamentoEletroduto.objects.get(tb_dim_tip_condutores_cabo=formacao_cabo,
                                                                               tb_dim_tip_secao_cabo=secao_cabo)
            caractere_eletroduto = id_eletroduto.tb_dim_tip_id_eletroduto.tb_diameter_tip_identify
            if codigo_tipico[3] in ['L']:
                lista_caracteres.append('0')
            else:
                lista_caracteres.append(str(caractere_eletroduto))

            # BUSCA PELO CARACTERE DA POTÊNCIA E CARCACA
            equipamento_id = TbEquipEletric.objects.get(tb_eq_ele_tag=motor,
                                                       tb_eq_ele_id_os_p=os_projeto)
            potencia_equip = equipamento_id.tb_eq_ele_potencia_kw
            acess_equip = equipamento_id.pk
            carcaca = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=acess_equip).tb_info_motor_carcaca
            if carcaca is None or carcaca == '':
                return {'status': 'error',
                        'desc_status': 'Favor cadastrar carcaça para todos os motores antes de continuar!',
                        'tipicos': [],
                        'tipicos_acessorios': [],
                        'mensagem_erros': [],
                        'lista_equipamentos': [],
                        'lista_equipamentos_acessorios': []}
            int_carcaca = extrair_numeros(carcaca)
            tipo_conexao = determinar_tipo(codigo_tipico)
            buscar_carcaca = TbTipicosForcaFuroCaixaEquip.objects.filter(tb_caixa_equip_tip_pmin__lte=potencia_equip,
                                                                         tb_caixa_equip_tip_pmax__gte=potencia_equip,
                                                                         tb_caixa_equip_tip_carcmin__lte=int_carcaca,
                                                                         tb_caixa_equip_tip_carcmax__gte=int_carcaca,
                                                                         tb_caixa_equip_tip_tipo=tipo_conexao).first()
            if buscar_carcaca and codigo_tipico[8] != 'F':
                caractere_carcaca = buscar_carcaca.tb_caixa_equip_tip_identify
                lista_caracteres.append(caractere_carcaca)
            elif codigo_tipico[8] == 'F':
                caractere_carcaca = '0'
                lista_caracteres.append(caractere_carcaca)
            else:
                mensagem_erros.append(f'{motor}: carcaça e potência não compatível com tabela de dimencionamento\n\n\n')
                motores_erros.append(motor)
                continue
                #lista_caracteres.append('X')

            # BUSCA PELO CARACTERE DA QUANTIDADE DE CABOS

            maior_valor_rev = TbRevListaCabos.objects.filter(
                tb_rev_lc_id_os=os_projeto,
                tb_rev_lc_id_area=area_projeto,
                tb_rev_lc_destino=motor,
                tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES'
            ).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()

            quant_cabo_equip = TbRevListaCabos.objects.filter(tb_rev_lc_id_os=os_projeto,
                                                        tb_rev_lc_id_area=area_projeto,
                                                        tb_rev_lc_destino=motor,
                                                        tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES',
                                                        tb_rev_lc_rev_consolidado=maior_valor_rev).count()
            lista_caracteres.append(str(quant_cabo_equip))
            if ((codigo_tipico[3] == 'B' or codigo_tipico[3] == 'F' or codigo_tipico[3] == 'P') and quant_cabo_equip > 1):
                mensagem_erros.append(f'{motor}: instalação por eletroduto só aceita um cabo por fase\n\n\n')
                motores_erros.append(motor)
                continue
            codigo_completo = ""

            indice_lista = 0
            for indice, caractere in enumerate(codigo_tipico):
                if (caractere == 'X' and indice > 1):
                    # Substituir 'X' pelo próximo elemento da lista
                    codigo_completo += lista_caracteres[indice_lista]
                    indice_lista += 1  # Incrementar o índice da lista para o próximo elemento
                else:
                    codigo_completo += caractere  # Manter o caractere original se não for 'X'
            adress_equipamento = equipamento_id
            equipamento_existente = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq=adress_equipamento).first()
            codigo_completo = codigo_motor_ajuste_cabos(codigo_completo, [motor], os_projeto, dict_request['area'], area_projeto)
            if equipamento_existente:
                equipamento_existente.tb_equipamento_tip_cod = codigo_completo
                equipamento_existente.save()
            else:
                nova_query = TbTipicosForcaEquipamentos(tb_equipamento_tip_eq=adress_equipamento,
                                                        tb_equipamento_tip_cod=codigo_completo)
                nova_query.save()



            if codigo_completo not in lista_tipicos:
                lista_tipicos.append(codigo_completo)

            QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_projeto, tb_eq_ele_tipo='MO',
                                                     tb_eq_ele_tag=motor)
            TagInOsPk = [i.pk for i in QsetEqps]
            BuscaAcessorios = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=TagInOsPk)


            for id_acessorio in BuscaAcessorios:
                if codigo_completo[3] in ['B', 'F', 'P']:
                    tipico_acessorio = 'A' + codigo_tipico[1:11] + '0'

                    dict_acessorios = funcao_exibe_tipico_acessorio(motor, dict_request['os'], tipico_acessorio)
                    for key, element in dict_acessorios.items():
                        key = codigo_acessorios_ajuste_cabos(key, [motor], os_projeto, area_projeto)
                        id_element = element.pk
                        tipico_acess_existente = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess=id_element).first()

                        if tipico_acess_existente:
                            tipico_acess_existente.tb_acessequips_tip_cod = key
                            tipico_acess_existente.save()

                        else:
                            nova_query = TbTipicosForcaAcessequips(tb_acessequips_tip_cod=key,
                                                                    tb_acessequips_tip_acess=element)
                            nova_query.save()

                        if key not in lista_completa_acessorios:
                            lista_completa_acessorios.append(key)
                    #if motor not in equipamento_com_acessorios:
                    #    equipamento_com_acessorios.append(motor)
                else:
                    equipamento_com_acessorios.append(motor)

            #for elemento in tipico_acessorios:
            #    if elemento not in lista_completa_acessorios:
            #        lista_completa_acessorios.append(elemento)



        except Exception as e:
            print(e)
            continue

    return {'status': 'success',
            'desc_status': 'detalhes típicos incluídos com sucesso!',
            'tipicos': lista_tipicos,
            'tipicos_acessorios': lista_completa_acessorios,
            'mensagem_erros': mensagem_erros,
            'lista_equipamentos': motores_erros,
            'lista_equipamentos_acessorios': equipamento_com_acessorios}

    #return {'success': 'detalhes típicos incluídos com sucesso!', 'tipicos': lista_tipicos}

def cadastrar_tipicos_suportes(dict_request):
    return {'status': 'success',
            'desc_status': 'detalhes típicos incluídos com sucesso!',
            'tipicos': [],
            'tipicos_acessorios': [],
            'mensagem_erros': [],
            'lista_equipamentos': [],
            'lista_equipamentos_acessorios': []}


def determinar_tipo(caracteres):
    if len(caracteres) >= 9 and caracteres[8] == "M":
        return "MÉTRICA"
    elif len(caracteres) >= 9 and caracteres[8] == "N":
        return "NPT"
    else:
        return "BSP"

def extrair_numeros(texto):
    numeros = ''
    for caractere in texto:
        if caractere.isdigit():
            numeros += caractere
    if numeros:
        return int(numeros)
    else:
        return None


def cadastrar_tipicos_acessorios(dict_request):

    lista_completa_acessorios = []
    codigo_tipico_acessorio = dict_request['codigo_tip']
    os_projeto = TbOsProjeto.objects.get(tb_os_p_num=dict_request['os']).pk
    area_projeto = TbArea.objects.get(tb_area_id_os_p=os_projeto,
                                      tb_area_nome=dict_request['area']).pk
    for equipamento in dict_request['motores']:
        try:
            id_equipamento=TbEquipEletric.objects.get(tb_eq_ele_tag=equipamento, tb_eq_ele_id_os_p=os_projeto).pk
            tipico_equipamento = TbTipicosForcaEquipamentos.objects.get(tb_equipamento_tip_eq=id_equipamento).tb_equipamento_tip_cod

            codigo_acessorio = (codigo_tipico_acessorio[:1] + tipico_equipamento[1] +
                                       codigo_tipico_acessorio[2:4] + tipico_equipamento[4] +
                                       codigo_tipico_acessorio[5:8] + tipico_equipamento[8] +
                                       codigo_tipico_acessorio[9] + tipico_equipamento[10] + '0')
            dict_acessorios = funcao_exibe_tipico_acessorio(equipamento, dict_request['os'], codigo_acessorio)
            #lista_completa_acessorios = lista_completa_acessorios + lista_final
            #BuscaAcessorios = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=id_equipamento)


            for key, element in dict_acessorios.items():
                lista_completa_acessorios.append(key)
                id_eqp = element.pk
                tipico_acess_existente = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess=id_eqp).first()
                erro_material = funcao_verificacao_acess(key, dict_request['os'])
                if erro_material == False:
                    return {'status': 'error',
                            'desc_status': 'Instalação não compatível com material',
                            'tipicos': [],
                            'tipicos_acessorios': [],
                            'mensagem_erros': [],
                            'lista_equipamentos': [],
                            'lista_equipamentos_acessorios': []}
                #tipico_acess_existente = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess=para_cadastrar).first()
                #lista_final[]
                key = codigo_acessorios_ajuste_cabos(key, [equipamento], os_projeto, area_projeto)
                if tipico_acess_existente:
                    tipico_acess_existente.tb_acessequips_tip_cod = key
                    tipico_acess_existente.save()

                else:
                    nova_query = TbTipicosForcaAcessequips(tb_acessequips_tip_cod=key, tb_acessequips_tip_acess=element)
                    nova_query.save()


        except:
            continue
        lista_completa_acessorios = list(set(lista_completa_acessorios))
    return {'status': 'success',
            'desc_status': 'detalhes típicos incluídos com sucesso!',
            'tipicos': lista_completa_acessorios,
            'tipicos_acessorios': [],
            'mensagem_erros': [],
            'lista_equipamentos': [],
            'lista_equipamentos_acessorios': []}

@shared_task(bind=True, name='eletrica.gera_caderno_tipicos')
def gera_caderno_tipicos(self, id_doc, area, file_capa, file_logo, debug=False):
    indice_lista = []
    folha = 4
    ####### GERA EQUIPAMENTOS DE ALIMENTAÇÃO DE CARGAS ######
    if not debug:
        progress = ProgressRecorder(gera_caderno_tipicos)
        progress.set_progress(1, 6, 'Gerando típicos para alimentação de equipamentos')
    else:
        progress = False
    path_to_copy = create_path()
    #folha, indice_lista = funcao_cad_processa_dwg_motor(id_doc, area, path_to_copy, file_logo, folha, indice_lista, progress)

    ####### CAPA ######
    try:
        nome_arquivo = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc).tb_doc_dt_num_cliente
        nome_capa = str(nome_arquivo) + ' - F01'
        new_path_capa = copy_block(file_capa, nome_capa + '.dwg', path_to_copy)
    except:
        pass

    ####### GERA ACESSORIOS DE ALIMENTAÇÃO DE CARGAS ######
    if not debug:
        progress.set_progress(2, 6, 'Gerando típicos para alimentação de acessórios')

    folha, indice_lista = funcao_cad_processa_dwg_acessorios(id_doc, area, path_to_copy, file_logo, folha, indice_lista, progress)


    ####### GERA ACESSORIOS DE ALIMENTAÇÃO DE CARGAS ######
    if not debug:
        progress.set_progress(3, 6, 'Gerando típicos para alimentação de acessórios')

    folha, indice_lista = funcao_cad_processa_dwg_derivacoes(id_doc, area, path_to_copy, file_logo, folha, indice_lista, progress)


    ####### GERA FIXACOES E SUPORTES PELA PLANTA ######
    if not debug:
        progress.set_progress(4, 6, 'Gerando típicos para fixações e suportes')
    folha, indice_lista = funcao_cad_processa_dwg_pela_planta(id_doc, area, path_to_copy, file_logo, folha, indice_lista, progress)

    ####### GERA INDICES ######
    if not debug:
        progress.set_progress(5, 6, 'Gerando típicos para os índices')
    funcao_cad_processa_dwg_indices(id_doc, area, path_to_copy, file_logo, indice_lista, progress)

    funcao_aux_deletar_arquivos_bak(path_to_copy)


    if not debug:
        progress.set_progress(6, 6, 'Concluído!')
    return zip_path(path_to_copy)


def funcao_salva_materiais(dict_request):
    os = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1'])
    area = TbTipicosForcaArea.objects.get(tb_area_tip_desc=dict_request['AREA'])
    todas_areas = TbTipicosForcaArea.objects.all()
    id_area = area.pk
    id_os = os.pk
    TbTiposMateriaisForca.objects.filter(tb_tm_fc_nome__startswith='FIXACAO LEITO', tb_tm_fc_area=id_area, tb_tm_fc_os=id_os).delete()


    for material in dict_request['MATERIAIS']:
        chave = next(chave for chave in material if chave != 'QUANTIDADE')
        if chave in ['CONDULETE', 'LUVA']:
            material['QUANTIDADE'] = 0
            for ar in todas_areas:
                id_ar = ar.pk
                BuscaMaterial = TbTiposMateriaisForca.objects.filter(tb_tm_fc_area=id_ar, tb_tm_fc_os=id_os,
                                                                     tb_tm_fc_nome=chave).first()
                if BuscaMaterial:
                    BuscaMaterial.tb_tm_fc_cod = material[chave]
                    BuscaMaterial.tb_tm_fc_quant = material['QUANTIDADE']
                    BuscaMaterial.save()
                else:
                    add_material = TbTiposMateriaisForca(tb_tm_fc_os=os, tb_tm_fc_area=ar, tb_tm_fc_nome=chave,
                                                         tb_tm_fc_cod=material[chave],
                                                         tb_tm_fc_quant=material['QUANTIDADE'])
                    add_material.save()
        else:
            BuscaMaterial = TbTiposMateriaisForca.objects.filter(tb_tm_fc_area=id_area, tb_tm_fc_os=id_os,
                                                                tb_tm_fc_nome=chave).first()

            if BuscaMaterial:
                BuscaMaterial.tb_tm_fc_cod = material[chave]
                BuscaMaterial.tb_tm_fc_quant = material['QUANTIDADE']
                BuscaMaterial.save()
            else:
                add_material = TbTiposMateriaisForca(tb_tm_fc_os=os, tb_tm_fc_area=area, tb_tm_fc_nome=chave,
                                                        tb_tm_fc_cod=material[chave],
                                                        tb_tm_fc_quant=material['QUANTIDADE'])
                add_material.save()



#def equipamentos_com_acessorios(TbOs, TipoEquip, TipoEquip, TagInOs):
#
#    QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=TbOs, tb_eq_ele_tipo=TipoEquip,
#                                                 tb_eq_ele_tag__in=TagInOs)
#    TagInOsPk = [i.pk for i in QsetEqps]
#    BuscaAcessorios = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=TagInOsPk)
#
#    MotAcessorios = [i.tb_ace_eqp_id_eqp.tb_eq_ele_tag for i in BuscaAcessorios]
#    Acessorios = list(set(MotAcessorios))
#    return  Acessorios



#def buscar_diamentro_eletroduto_acessorios():


def funcao_verifica_materiais_disponíveis(tipo_material, opcoes):
    tipo_material = tipo_material + tipo_material
    for opcao in opcoes:
        palavras_chave=opcao['value'].split
        palavras_chave = [palavra.upper() for palavra in palavras_chave if len(palavra) >= 4]
    print()


def funcao_remover_repetidos(dados, associacoes):
    resultado_dados = {}
    resultado_associacoes = {}

    for chave, itens in dados.items():
        # Dicionário temporário para armazenar itens combinados
        itens_combinados = {}
        numero_modificacoes = 0
        for item in itens:
            coda1 = item['DESCRICAO']
            if coda1 in itens_combinados:
                # Se o item já existe, soma os quantitativos
                itens_combinados[coda1]['QUANT'] += item['QUANT']
                for key, element in associacoes[chave].items():
                    associacoes[chave][key] = associacoes[chave][key] - numero_modificacoes
                    if item['ITEM'] == element:
                        associacoes[chave][key] = itens_combinados[coda1]['ITEM']
                        numero_modificacoes = numero_modificacoes + 1
            else:
                # Caso contrário, adiciona o item ao dicionário temporário
                itens_combinados[coda1] = item.copy()

        # Transformar o dicionário de itens combinados em uma lista ordenada
        lista_ordenada = sorted(itens_combinados.values(), key=lambda x: x['ITEM'])

        # Ajustar os itens para que estejam em ordem sequencial
        for indice, item in enumerate(lista_ordenada):
            item['ITEM'] = indice + 1

        resultado_dados[chave] = lista_ordenada

    return resultado_dados, associacoes

def lista_formacao_cabo(lista_cargas_destino, lista_abas, os_id):
    id_tipo_funcao = [celula.pk for celula in TbTipoCaboFuncao.objects.filter(tb_tc_f_nome__in=lista_abas)]
    #TbFuncaoGeral.objects.filter(tb_fg_id_tc=ids_tipo_funcao)]
    #ids_funcao_os = [celua.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_fg__in=id_tipo_funcao, tb_fos_id_os=os_id)]

@shared_task(bind=True, name='eletrica.funcao_gera_dwg_materiais_planta')
def funcao_gera_dwg_materiais_planta(self, dict_request, debug=False):
    if not debug:
        progress = ProgressRecorder(funcao_gera_dwg_materiais_planta)
        progress.set_progress(1, 3, 'Buscando materiais')
    os_id = TbOsProjeto.objects.get(tb_os_p_num=dict_request['OSA1PRO']).pk
    ######### GERA DICIONARIO DE MATERIAIS ##########
    item = 1
    # ---------- ACESSÓRIOS DE ELETRODUTO ------------ #
    lista_materiais = [{'CODA1': celula.tb_tfae_codigo, 'QUANT': celula.tb_tfae_quantidade} for celula in
                       TbTipicosForcaAcessEletr.objects.filter(tb_tfae_os=os_id)]
    for acessorio in lista_materiais:
        try:
            inicio_descricao = TbMaterial.objects.filter(material_code=acessorio['CODA1']).first().material_short_desc
            fim_descricao = TbMaterial.objects.filter(material_code=acessorio['CODA1']).first().material_dimension
            acessorio['DESCRICAO'] = inicio_descricao + fim_descricao
            acessorio['UNID'] = TbMaterial.objects.filter(material_code=acessorio['CODA1']).first().material_unit
        except:
            acessorio['DESCRICAO'] = 'Material não encontrado'
            acessorio['UNID'] = '-'
        acessorio['ITEM'] = item
        item = item + 1
    # ---------- PEÇAS DE ELETRODUTOS ----------- #
    QsetEletroduto = TbTiposMateriaisForca.objects.filter(tb_tm_fc_area=10, tb_tm_fc_nome='ELETRODUTO').first()
    if QsetEletroduto:
        codigo_eletroduto = QsetEletroduto.tb_tm_fc_cod
    else:
        codigo_eletroduto = TbTiposMateriaisForca.objects.filter(tb_tm_fc_nome='ELETRODUTO').first().tb_tm_fc_cod

    lista_fixacao = [{'CODA1': celula.tb_tffp_tipico_cod, 'QUANT': celula.tb_tffp_comprimento} for celula in
                     TbTipicoForcaFixacaoPlanta.objects.filter(tb_tffp_id_os=os_id)]

    QsetLuva = TbTipicosForcaAcessEletr.objects.filter(tb_tfae_os=os_id, tb_tfae_nome__icontains='Luva').first()
    peca_eletroduto = QsetLuva.tb_tfae_pc_eletr
    tipo_rosca_eletroduto = QsetLuva.tb_tfae_codigo[10]
    for fixacao in lista_fixacao:
        fixacao['QUANT'] = (fixacao['QUANT'] + 2) // peca_eletroduto
        fixacao['CODA1'] = codigo_eletroduto + '0' + fixacao['CODA1'][8] + tipo_rosca_eletroduto
        try:
            inicio_descricao = TbMaterial.objects.filter(material_code=fixacao['CODA1']).first().material_short_desc
            fim_descricao = TbMaterial.objects.filter(material_code=fixacao['CODA1']).first().material_dimension
            fixacao['DESCRICAO'] = inicio_descricao + fim_descricao
            fixacao['UNID'] = TbMaterial.objects.filter(material_code=fixacao['CODA1']).first().material_unit
        except:
            acessorio['DESCRICAO'] = 'Material não encontrado'
        fixacao['ITEM'] = item
        item = item + 1
        lista_materiais.append(fixacao)
    ######### GERAÇÃO DO DWG ##########
    acad = CadControl().win32
    sleep(3)
    caminho_dwg = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='template_simples').tb_gfbt_dir_dwg

    acad.Documents.Open(caminho_dwg)
    sleep(2)
    if not debug:
        progress.set_progress(2, 3, 'Gerando DWG')
    QsetComponemte = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='componente')
    caminho_componente = QsetComponemte.tb_gfbt_dir_dwg
    insert_x_componente = QsetComponemte.tb_gfbt_posicao_insert_x
    insert_y_componente = QsetComponemte.tb_gfbt_posicao_insert_y
    altura_componente = QsetComponemte.tb_gfbt_dist_max_y
    modelspace = acad.ActiveDocument.ModelSpace
    y = insert_y_componente
    x = insert_x_componente
    for linha in lista_materiais:
        try:
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0.0))
            block_ref = modelspace.InsertBlock(insertion_point, caminho_componente, 1.0, 1.0, 1.0, 0.0)
            sleep(0.5)
            for attrib in block_ref.GetAttributes():
                if attrib.TagString in linha.keys():
                    attrib.TextString = linha[attrib.TagString]
                    sleep(0.3)
            y = y + altura_componente
        except Exception as e:
            print()
    funcao_aux_inserir_dados_autocad(acad, {'Formato': {'QUANT': 1},
                                            'Titulo_tipico': {'REVISAO': 0,
                                                              'DESCRICAO_2': 'ÍNDICE',
                                                              'FOLHA': 2, 'CODIGO': '-'}})
    path_to_copy = create_path()
    caminho_dwg = path_to_copy + '\\MATERIAIS ELETRODUTO.dwg'
    acad.ActiveDocument.SaveAs(caminho_dwg)
    sleep(2)
    acad.ActiveDocument.Close()
    sleep(2)
    os.system(f"C:\\a1fer\\kill_cad.bat")
    sleep(1)
    if not debug:
        progress.set_progress(3, 3, 'Concluído!')
    return zip_path(path_to_copy)



def confere_tipo_infra_carga(os, motor):
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=motor, tb_eq_ele_id_os_p=os_id).pk
    lista_ids_fg = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_tipo='ALIMENTACAO')]
    lista_ids_fos = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_os=os_id, tb_fos_id_fg__in=lista_ids_fg)]
    id_ligacao = TbLigacao.objects.get(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=lista_ids_fos).pk
    id_lc = TbListaCabos.objects.get(tb_lista_cabos_id_lig=id_ligacao).pk
    QsTipoInfra = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc=id_lc).first()
    if QsTipoInfra.tb_lc_tags_tipo_select == 1:
        tipo_instalacao = QsTipoInfra.tb_lc_tags_tipo_instalacao_manual
    else:
        tipo_instalacao = QsTipoInfra.tb_lc_tags_tipo_instalacao
    return tipo_instalacao



def busca_comprimento(caractere_diametro, osnum, area):
    os_id = TbOsProjeto.objects.get(tb_os_p_num=osnum).pk
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=osnum)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    lista_eqps = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag__in=TagInOs)]
    lista_erros = list()
    ################### BUSCA DIAMETROS ELETRODUTOS EM EQUIPAMENTOS #########
    QsCadastrados = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq__in = lista_eqps)
    soma_comprimento = 0

    for cadastro in QsCadastrados:
        codigo = cadastro.tb_equipamento_tip_cod
        if codigo[6] == caractere_diametro:
            eqp_tag = cadastro.tb_equipamento_tip_eq.tb_eq_ele_tag
            id_eqp = cadastro.tb_equipamento_tip_eq.pk
            soma_comprimento, lista_erros = atualiza_comprimento(os_id, id_eqp, eqp_tag, soma_comprimento, lista_erros, 'ALIMENTACAO')

    ############# BUSCA COMPRIMENTO DE ELETRODUTOS EM ACESSORIOS ########
    lista_acess_cadastrados = [celula.pk for celula in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=lista_eqps)]
    QsAcessCadastrados = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess__in = lista_acess_cadastrados)
    for cadastro in QsAcessCadastrados:
        codigo = cadastro.tb_acessequips_tip_cod
        if codigo[6] == caractere_diametro:
            eqp_tag = cadastro.tb_acessequips_tip_acess.tb_ace_eqp_id_eqp.tb_eq_ele_tag
            id_eqp = cadastro.tb_acessequips_tip_acess.tb_ace_eqp_id_eqp.pk
            soma_comprimento, lista_erros = atualiza_comprimento(os_id, id_eqp, eqp_tag, soma_comprimento, lista_erros, 'ACESSORIO')
    return soma_comprimento, lista_erros


def atualiza_comprimento(os_id, id_eqp, eqp_tag, soma_comprimento, lista_erros, tipo_funcao):
    fg_ids = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_tipo=tipo_funcao)]
    fos_ids = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_fg__in=fg_ids, tb_fos_id_os=os_id)]
    QsLigacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=fos_ids)
    for RegLig in QsLigacao:
        id_ligacao = RegLig.pk
        id_lc = TbListaCabos.objects.get(tb_lista_cabos_id_lig=id_ligacao).pk
        QsTagsLc = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc=id_lc).first()
        if QsTagsLc.tb_lc_tags_tipo_select == 1:
            tipo_instalacao = QsTagsLc.tb_lc_tags_tipo_instalacao_manual
        else:
            tipo_instalacao = QsTagsLc.tb_lc_tags_tipo_instalacao
        if tipo_instalacao == 'ELETRODUTO':
            QsRota = TbRota.objects.filter(tb_rota_id_lig=id_ligacao)
            if QsRota.exists():
                QsRota = QsRota.first()
                check = QsRota.tb_rota_comp_elet_check
                if QsRota.tb_rota_comp_elet_check == 1:
                    comprimento_infra_cadastro = QsRota.tb_rota_comp_elet_manual
                else:
                    comprimento_infra_cadastro = QsRota.tb_rota_comp_elet
                if comprimento_infra_cadastro == '':
                    lista_erros.append(
                        f'{eqp_tag} - Comprimento de eletroduto não cadastrado para este motor\n')
                    return soma_comprimento, lista_erros
                comprimento_infra_cadastro = float(comprimento_infra_cadastro)
                soma_comprimento = soma_comprimento + comprimento_infra_cadastro
            else:
                lista_erros.append(
                    f'{eqp_tag} - {tipo_funcao} - Comprimento de eletroduto não cadastrado para este motor\n')
                return soma_comprimento, lista_erros
    return soma_comprimento, lista_erros