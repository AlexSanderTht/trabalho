from .models import *
import pandas as pd
import os
from time import sleep
from eletrica.add_classificacao_dte import funcao_exibe_tipico_acessorio, funcao_exibe_motores_docs

def cadastrar_tipicos(dict_request):
    lista_tipicos = []

    lista_completa_acessorios = []
    codigo_tipico = dict_request['codigo_tip']
    os_projeto = TbOsProjeto.objects.get(tb_os_p_num=dict_request['os']).pk
    area_projeto = TbArea.objects.get(tb_area_id_os_p=os_projeto,
                                      tb_area_nome=dict_request['area']).pk
    mensagem_erros = []
    motores_erros = []
    equipamento_com_acessorios = []
    for motor in dict_request['motores']:
        try:
            lista_caracteres = []

            tipico_acessorios = []
            # BUSCA PELO CARACTERE DO DIAMENTRO DO ELETRODUTO
            cabo_equip = TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_projeto,
                                                            tb_rev_lc_id_area=area_projeto,
                                                            tb_rev_lc_destino=motor,
                                                            tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES').first()
            formacao_cabo = cabo_equip.tb_rev_lc_formacao
            str_secao_cabo = cabo_equip.tb_rev_lc_secao
            if "," in str_secao_cabo:
                str_secao_cabo = str_secao_cabo.replace(',', '.')
            secao_cabo = float(str_secao_cabo)
            id_eletroduto = TbTipicosForcaDimencionamentoEletroduto.objects.get(tb_dim_tip_condutores_cabo=formacao_cabo,
                                                                               tb_dim_tip_secao_cabo=secao_cabo)
            caractere_eletroduto = id_eletroduto.tb_dim_tip_id_eletroduto.tb_diameter_tip_identify
            lista_caracteres.append(str(caractere_eletroduto))

            # BUSCA PELO CARACTERE DA POTÊNCIA E CARCACA
            equipamento_id = TbEquipEletric.objects.get(tb_eq_ele_tag=motor,
                                                       tb_eq_ele_id_os_p=os_projeto)
            potencia_equip = equipamento_id.tb_eq_ele_potencia_kw
            acess_equip = equipamento_id.pk
            carcaca = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=acess_equip).tb_info_motor_carcaca
            int_carcaca = extrair_numeros(carcaca)
            tipo_conexao = determinar_tipo(codigo_tipico)
            buscar_carcaca = TbTipicosForcaFuroCaixaEquip.objects.filter(tb_caixa_equip_tip_pmin__lte=potencia_equip,
                                                                         tb_caixa_equip_tip_pmax__gte=potencia_equip,
                                                                         tb_caixa_equip_tip_carcmin__lte=int_carcaca,
                                                                         tb_caixa_equip_tip_carcmax__gte=int_carcaca,
                                                                         tb_caixa_equip_tip_tipo=tipo_conexao).first()
            if buscar_carcaca:
                caractere_carcaca = buscar_carcaca.tb_caixa_equip_tip_identify
                lista_caracteres.append(caractere_carcaca)
            else:
                mensagem_erros.append(f'{motor}: carcaça e potência não compatível com tabela de dimencionamento\n\n\n')
                motores_erros.append(motor)
                continue
                #lista_caracteres.append('X')

            # BUSCA PELO CARACTERE DA QUANTIDADE DE CABOS
            quant_cabo_equip = TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_projeto,
                                                        tb_rev_lc_id_area=area_projeto,
                                                        tb_rev_lc_destino=motor,
                                                        tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES').count()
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
                #tipico_acess_existente = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess=para_cadastrar).first()
                #lista_final[]
                if tipico_acess_existente:
                    tipico_acess_existente.tb_acessequips_tip_cod = codigo_acessorio
                    tipico_acess_existente.save()

                else:
                    nova_query = TbTipicosForcaAcessequips(tb_acessequips_tip_cod=key,
                                                            tb_acessequips_tip_acess=element)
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



def gera_caderno_tipicos(id_doc):
    codigo_tipico = 'MO-L1S00F0060'
    #dicionario_entrada = {'MC-B1E21B1210': ['teste1', 'teste2']}
    #dicionario_entrada2 = {'MC-B1E21B1210': ['TAGmot1', 'TAGmot2'], 'MC - B1E31B5210': ['TAGmot3', 'TAGmot4']}
    os = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_doc).tb_doc_dt_id_os.tb_os_p_num
    lista_cabecalhos=funcao_exibe_motores_docs(id_doc, os)
    codigo_tipico = 'MO-L1S00F0060'
    file = funcao_find_best_match('C:\A1FER\htdocs\GERENCIAR_TIPICOS\FORCA E CONTROLE', codigo_tipico)
    print()



def compare_names(reference, candidate):
    """Compare two strings character by character and return the count of matching characters from the start."""
    match_count = 0
    for ref_char, cand_char in zip(reference, candidate):
        if ref_char == cand_char:
            match_count += 1
        if cand_char != 'X' and cand_char != ref_char:
            #match_count = match_count - 1
            break
    return match_count


def funcao_find_best_match(directory, reference_name):
    files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
    best_match = None
    max_match_length = 0

    for file in files:
        match_length = compare_names(reference_name, file)
        if match_length > max_match_length:
            max_match_length = match_length
            best_match = file

    return best_match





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
