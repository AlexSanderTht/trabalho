from django.db import transaction
from intranet.models import TbUnidadeNegocio as IntranetUnidadeNegocio, TbAreas as IntranetAreas, TbAreasGrupo as IntranetAreasGrupo
from .models import TbUnidadeNegocio as SgqUnidadeNegocio, TbArea as SgqArea, TbSubArea as SgqSubArea
from a1hub.models import TbPerson as A1HubPerson
from .models import TbPerson as SgqPerson

def transferir_unidade_negocio():
    """Transfere dados de UnidadeNegocio do Intranet para o sgq."""

    intranet_unidades = IntranetUnidadeNegocio.objects.all()

    for intranet_unidade in intranet_unidades:
        # Verifica se já existe no sgq usando o código como referência
        if not SgqUnidadeNegocio.objects.filter(tb_uni_neg_cod=intranet_unidade.tb_un_neg_cod).exists():
            SgqUnidadeNegocio.objects.create(
                tb_uni_neg_cod=intranet_unidade.tb_un_neg_cod
            )
            print(f"Unidade de negócio {intranet_unidade.tb_un_neg_cod} transferida.")
        else:
            print(f"Unidade de negócio {intranet_unidade.tb_un_neg_cod} já existe no sgq.")



def transferir_areas_grupo():
    """Transfere dados de AreasGrupo do Intranet para Area do sgq."""

    intranet_grupos = IntranetAreasGrupo.objects.all()

    for intranet_grupo in intranet_grupos:
        # Busca a unidade de negócio correspondente no sgq
        try:
           sgq_unidade_negocio = SgqUnidadeNegocio.objects.get(tb_uni_neg_cod=IntranetUnidadeNegocio.objects.get(pk=intranet_grupo.tb_area_grp_id_un_neg).tb_un_neg_cod)
        except SgqUnidadeNegocio.DoesNotExist:
            print(f"Unidade de negócio para grupo {intranet_grupo.tb_area_grp_cod} não encontrada no sgq. Pulando.")
            continue  # Pula para o próximo grupo se a unidade não existir no sgq

        # Verifica se já existe no sgq usando o código como referência
        if not SgqArea.objects.filter(tb_area_cod=intranet_grupo.tb_area_grp_cod).exists():
            SgqArea.objects.create(
                tb_area_id_un_neg=sgq_unidade_negocio,
                tb_area_cod=intranet_grupo.tb_area_grp_cod,
                tb_area_cod_nome=intranet_grupo.tb_area_grp_descricao, # Assumindo que a descrição é o nome
            )
            print(f"Grupo de áreas {intranet_grupo.tb_area_grp_cod} transferido.")
        else:
            print(f"Grupo de áreas {intranet_grupo.tb_area_grp_cod} já existe no sgq.")


def transferir_areas():
    """Transfere dados de Areas do Intranet para SubArea do sgq."""

    intranet_areas = IntranetAreas.objects.all()

    for intranet_area in intranet_areas:
        # Verifica se já existe no sgq usando o nome como referência (unique)
        if not SgqSubArea.objects.filter(tb_sub_ar_nome=intranet_area.tb_area_descricao).exists():

            # Encontra a área pai no sgq.  A lógica aqui é crucial e depende de como você quer relacionar as áreas.
            # No exemplo abaixo, estou usando o primeiro grupo de áreas que encontrar com o mesmo código.
            try:

                intranet_grupo = IntranetAreasGrupo.objects.get(pk=intranet_area.tb_area_id_areas_grp)
                sgq_area = SgqArea.objects.get(tb_area_cod=intranet_grupo.tb_area_grp_cod)

            except (IntranetAreasGrupo.DoesNotExist, SgqArea.DoesNotExist):
                 print(f"Grupo de áreas ou área pai para {intranet_area.tb_area_descricao} não encontrada. Pulando.")
                 continue

            SgqSubArea.objects.create(
                tb_sub_ar_id_area=sgq_area,
                tb_sub_ar_nome=intranet_area.tb_area_descricao
            )
            print(f"Área {intranet_area.tb_area_descricao} transferida.")
        else:
            print(f"Área {intranet_area.tb_area_descricao} já existe no sgq.")

# Exemplo de uso (em um arquivo tasks.py ou onde você quiser agendar as tarefas):


def transferir_tb_person():
    """Transfere dados de TbPerson do a1hub para o sgq."""

    # Busca todos os registros da TbPerson no banco a1hub
    a1hub_persons = A1HubPerson.objects.all()

    for person in a1hub_persons:
        # Verifica se a pessoa já existe no banco sgq, com base no CPF (ou outro campo único)
        if not SgqPerson.objects.filter(tb_per_cpf=person.tb_per_cpf).exists():
            # Cria o novo registro no banco sgq
            SgqPerson.objects.create(
                tb_per_id_cg=person.tb_per_id_cg,
                tb_per_id_proth=person.tb_per_id_proth,
                tb_per_status=person.tb_per_status,
                tb_per_id_ldap=person.tb_per_id_ldap,
                tb_per_name=person.tb_per_name,
                tb_per_initials=person.tb_per_initials,
                tb_per_gender=person.tb_per_gender,
                tb_per_birthday=person.tb_per_birthday,
                tb_per_cpf=person.tb_per_cpf
            )
            print(f"Pessoa {person.tb_per_name} transferida para o SGQ.")
        else:
            print(f"Pessoa {person.tb_per_name} já existe no SGQ.")



 # Se você estiver usando Celery
def transferir_dados_intranet_sgq():
    with transaction.atomic(): # Garante a consistência dos dados
        transferir_unidade_negocio()
        transferir_areas_grupo()
        transferir_areas()
        transferir_tb_person()


def transferir_dados():
    transferir_dados_intranet_sgq()