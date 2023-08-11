from ..models import *
from .serializers import *
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import Http404
from django.db import IntegrityError
import re
import json
from django.http import JsonResponse
from a1hub.models import TbPerson, TbToolAccess
from ..defines import *
from ..utils import create_morring_ci, create_form_cabo, verify_acess_tool_a1pro, find_area_sub_area_by_os_tag, make_a_call_eqps, update_or_create_funcao_geral, create_lig
from django.http import QueryDict


class Acessorios(APIView):

    @verify_acess_tool_a1pro('Acessorios')
    def get(self, request, format=None):
        """
        Método de requisição get manda todos os acessorios para o front
        """
        acessorios = TbAcessorios.objects.all()
        serializer = AcessorioSerializer(acessorios, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        """
        Metodo de requisição post cadastra um novo acessorio no banco
        """
        serializer = AcessorioSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse({'success': True, 'data': 'Acessório cadastrado com sucesso!'})
        return JsonResponse({'success': False, 'error': 'Já existe um Acessório com este código.'})


class ManipulingAcessorios(APIView):

    def get_object(self, pk):
        """
        Pega aqui o objeto no banco de acordo com a primary key
        """
        try:
            return TbAcessorios.objects.get(pk=pk)
        except TbAcessorios.DoesNotExist:
            raise Http404

    def put(self, request, pk, format=None):
        """
        Método de requisição put para atualizar o acessorio no banco
        """
        acessorio = TbAcessorios.objects.filter(tb_acess_id=pk)
        if request.data['tb_acess_nome'] == acessorio[0].tb_acess_nome and request.data['tb_acess_desc'] == acessorio[0].tb_acess_desc:
            return JsonResponse({'success': False, 'error': 'Os valores de nome e descrição são iguais aos valores existentes.'})
        else:
            acessorio = TbAcessorios.objects.filter(tb_acess_id=pk)
            if acessorio.exists():
                try:
                    register_aces = TbAcessorios(tb_acess_id=acessorio[0].pk, tb_acess_nome=request.data['tb_acess_nome'],
                                               tb_acess_desc=request.data['tb_acess_desc'])
                    register_aces.save()
                    return JsonResponse({'success': True, 'data': 'Alterado!'})
                except:
                    return JsonResponse({'success': False, 'error': 'Ocorreu um erro.'})

    def delete(self, request, pk, format=None):
            """
            Método de requisição delete exclui o acessorio do banco
            """
            acessorio = self.get_object(pk)
            acessorio.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)


class Funcao(APIView):
    @verify_acess_tool_a1pro('Função')
    def get(self, request):
        all_funcs = TbFuncaoGeral.objects.all()
        return JsonResponse({'all_funcs': {ObjFuncGeral.pk: ObjFuncGeral.tb_fg_nome for ObjFuncGeral in all_funcs},
                             'tipos_func': list({ObjFuncGeral.tb_fg_tipo for ObjFuncGeral in all_funcs}),
                             'tipos_cabo_func': {ObjTipoCaboFunc.pk: ObjTipoCaboFunc.tb_tc_f_nome for ObjTipoCaboFunc
                                                 in TbTipoCaboFuncao.objects.all()}})

    # def post(self, request):
    #     """
    #     Metodo de requisição post cadastra um novo acessorio no banco
    #     """
    #     datas_func = json.loads(request.data['datas_func'])
    #     retorno = update_or_create_funcao_geral(datas_func)
    #     return JsonResponse({'return': retorno})
    def post(self, request, format=None):
        """
        Metodo de requisição post cadastra um novo acessorio no banco
        """
        serializer = FuncaoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse({'success': True, 'data': 'Função cadastrado com sucesso!'})
        return JsonResponse({'success': False, 'error': 'Já existe uma Função com este código.'})


class ManipulingFunc(APIView):

    def get_object(self, pk):
        """
        Pega aqui o objeto no banco de acordo com a primary key
        """
        try:
            return TbFuncaoGeral.objects.get(pk=pk)
        except TbAcessorios.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Ocorreu um erro.'})

    def put(self, request, pk):
        """
        Método de requisição put para atualizar o acessorio no banco
        """
        funcao = TbFuncaoGeral.objects.filter(tb_fg_id=pk)
        data = request.data
        funcao_0 = funcao[0]
        if (data['tb_fg_nome'] == funcao_0.tb_fg_nome and
            data['tb_fg_desc'] == funcao_0.tb_fg_desc and
            data['tb_fg_tensao'] == funcao_0.tb_fg_tensao and
            data['tb_fg_tipo'] == funcao_0.tb_fg_tipo and
            data['tb_fg_id_tc'] == funcao_0.tb_fg_id_tc):
            return JsonResponse({'success': False, 'error': 'Os valores de nome e descrição são iguais aos valores existentes.'})
        else:
            funcao = TbFuncaoGeral.objects.filter(tb_fg_id=pk)
            if funcao.exists():
                try:
                    id_tc = TbTipoCaboFuncao.objects.get(tb_tc_f_id=request.data['tb_fg_id_tc'])
                    register_func = TbFuncaoGeral(tb_fg_id=funcao[0].pk,
                                                tb_fg_nome=request.data['tb_fg_nome'],
                                                tb_fg_desc=request.data['tb_fg_desc'],
                                                tb_fg_tensao=request.data['tb_fg_tensao'],
                                                tb_fg_tipo=request.data['tb_fg_tipo'],
                                                tb_fg_id_tc=id_tc,
                                                  )
                    register_func.save()
                    return JsonResponse({'success': True, 'data': 'Alterado!'})
                except:
                    return JsonResponse({'success': False, 'error': 'Ocorreu um erro.'})

    def delete(self, request, pk):
        """
        Método de requisição delete exclui o acessorio do banco
        """
        funcao = self.get_object(pk)
        funcao.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class FuncaoPerOS(APIView):

    def get(self, request, os):
        search_fk_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
        obj_os = search_fk_os[0]
        funcaoOS = [{'id_func_os': ObjFuncOs.pk, 'nome_func_os': ObjFuncOs.tb_fos_id_fg.tb_fg_nome,
                     'id_func_geral': ObjFuncOs.tb_fos_id_fg.pk} for ObjFuncOs in
                    TbFuncaoOs.objects.filter(tb_fos_id_os=obj_os)]
        return JsonResponse({'all_funcs_os': funcaoOS})

    def post(self, request, os):
        search_fk_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
        obj_os = search_fk_os[0]
        id_fg = request.data['id']
        search_fk_fg = TbFuncaoGeral.objects.filter(tb_fg_id=id_fg)
        if search_fk_fg:
            obj_fg = search_fk_fg[0]
            try:
                register_func_os = TbFuncaoOs(tb_fos_id_fg=obj_fg, tb_fos_id_os=obj_os)
                register_func_os.save()
                return Response({'sucess': f'Função registrada na OS {os}!'})
            except IntegrityError:
                return Response({'erro': 'Essa função ja está registrada nessa OS!!'})
        else:
            return Response({'erro': 'Função não encontrada'})


class ManipulingFuncPerOS(APIView):

    def get_object(self, pk):
        try:
            return TbFuncaoOs.objects.get(pk=pk)
        except TbAcessorios.DoesNotExist:
            raise Http404

    def delete(self, request, pk):
        funcaoOS = self.get_object(pk)
        name_func = funcaoOS.tb_fos_id_fg.tb_fg_nome
        try:
            funcaoOS.delete()
            return Response({'sucess': f'Função por OS "{name_func}" excluida com sucesso'})
        except IntegrityError:
            return Response({'erro': f'Não podemos excluir a função por OS "{name_func}" '
                                     f'pois temos um equipamento eletrico ligado a ela'})


class AcessoriosPerOS(APIView):

    def get(self, request, os):
        search_fk_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
        obj_os = search_fk_os[0]
        acessOS = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=obj_os)
        serializer = AcessoriosPerOSSerializer(acessOS, many=True)
        return Response(serializer.data)

    def post(self, request, os):
        search_fk_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
        obj_os = search_fk_os[0]
        id_acs = request.data['id']
        search_fk_acs = TbAcessorios.objects.filter(tb_acess_id=id_acs)
        if search_fk_acs:
            obj_acs = search_fk_acs[0]
            try:
                register_acess_os = TbAcessoriosOs(tb_acess_os_id_acess=obj_acs, tb_acess_os_id_os_p=obj_os)
                register_acess_os.save()
                return Response({'sucess': f'Acessório registrado na OS {os}!'})
            except IntegrityError:
                return Response({'erro': 'Esse Acessório ja está registrado nessa OS!!'})
        else:
            return Response({'erro': 'Acessório não encontrada'})


class ManipulingAcessPerOS(APIView):

    def get_object(self, pk):
        try:
            return TbAcessoriosOs.objects.get(pk=pk)
        except TbAcessorios.DoesNotExist:
            raise Http404

    def delete(self, request, pk):
        acessOS = self.get_object(pk)
        name_acess = acessOS.tb_acess_os_id_acess.tb_acess_nome
        try:
            acessOS.delete()
            return Response({'sucess': f'Motor Acessório por OS "{name_acess}" excluido com sucesso'})
        except IntegrityError:
            return Response({'erro': f'Não podemos excluir o Motor Acessório por OS "{name_acess}" '
                                     f'pois temos um equipamento eletrico ligado a ele'})


class Sinais(APIView):

    @verify_acess_tool_a1pro('Sinais')
    def get(self, request, format=None):
        """
        Método de requisição get manda todos os sinais para o front
        """
        sinais = TbSinais.objects.all()
        serializer = SinaisSerializer(sinais, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        """
        Metodo de requisição post cadastra um novo sinal no banco
        """
        serializer = SinaisSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse({'success': True, 'data': 'Sinal cadastrado com sucesso!'})
        return JsonResponse({'success': False, 'error': 'Já existe um Sinal com este código.'})


class ManipulingSinais(APIView):

    def get_object(self, pk):
        """
        Pega aqui o objeto no banco de acordo com a primary key
        """
        try:
            return TbSinais.objects.get(pk=pk)
        except TbSinais.DoesNotExist:
            raise Http404

    def put(self, request, pk):
        """
        Método de requisição put para atualizar o acessorio no banco
        """
        sinal = TbSinais.objects.filter(tb_sinais_id=pk)
        if request.data['tb_sinais_nome'] == sinal[0].tb_sinais_nome and request.data['tb_sinais_desc'] == sinal[
            0].tb_sinais_desc:
            return JsonResponse({'success': False, 'error': 'Os valores de nome e descrição são iguais aos valores existentes.'})
        else:
            sinal = TbSinais.objects.filter(tb_sinais_id=pk)
            if sinal.exists():
                try:
                    register_sinais = TbSinais(tb_sinais_id=sinal[0].pk, tb_sinais_nome=request.data['tb_sinais_nome'], tb_sinais_desc=request.data['tb_sinais_desc'])
                    register_sinais.save()
                    return JsonResponse({'success': True, 'data': 'Alterado!'})
                except:
                    return JsonResponse({'success': False, 'error': 'Ocorreu um erro.'})


    def delete(self, request, pk):
        """
        Método de requisição delete exclui o acessorio do banco
        """
        sinal = self.get_object(pk)
        sinal.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SinaisPerOS(APIView):

    def get(self, request, os):
        search_fk_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
        obj_os = search_fk_os[0]
        sinalOS = TbSinaisOs.objects.filter(tb_sos_id_os_p=obj_os)
        serializer = SinaisPerOSSerializer(sinalOS, many=True)
        return Response(serializer.data)

    def post(self, request, os):
        search_fk_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
        obj_os = search_fk_os[0]
        id_sinais = request.data['id']
        search_fk_sinais = TbSinais.objects.filter(tb_sinais_id=id_sinais)
        if search_fk_sinais:
            obj_sinais = search_fk_sinais[0]
            try:
                register_sinais_os = TbSinaisOs(tb_sos_id_sinais=obj_sinais, tb_sos_id_os_p=obj_os)
                register_sinais_os.save()
                return Response({'sucess': f'Sinal registrado na OS {os}!'})
            except IntegrityError:
                return Response({'erro': 'Esse Sinal ja está registrado nessa OS!!'})
        else:
            return Response({'erro': 'Sinal não encontrado'})


class ManipulingSinaisPerOS(APIView):

    def get_object(self, pk):
        try:
            return TbSinaisOs.objects.get(pk=pk)
        except TbAcessorios.DoesNotExist:
            raise Http404

    def delete(self, request, pk):
        sinalOS = self.get_object(pk)
        name_sinal = sinalOS.tb_sos_id_sinais.tb_sinais_nome
        try:
            sinalOS.delete()
            return Response({'sucess': f'Sinal por OS "{name_sinal}" excluido com sucesso'})
        except IntegrityError:
            return Response({'erro': f'Não podemos excluir o Sinal por OS "{name_sinal}" '
                                     f'pois temos um equipamento eletrico ligado a ele'})

class Paineis(APIView):
    @verify_acess_tool_a1pro('Gav-Cubs')
    def get(self, request, os):
        paineis = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p__tb_os_p_num=os)
        serializer = PaineisSerializer(paineis, many=True)
        return Response(serializer.data)

class Cubiculos(APIView):
    @verify_acess_tool_a1pro('Gav-Cubs')
    def get(self, request, painel):
        cubs = TbCub.objects.filter(tb_cub_id_eq_ele__tb_eq_ele_tag=painel, tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')
        serializer = CubiculosSerializer(cubs, many=True)
        return Response(serializer.data)

class Gavetas(APIView):
    @verify_acess_tool_a1pro('Gav-Cubs')
    def get(self, request, painel):
        all_datas_with_lig = {}
        obj_gav = {}
        index = 0  # index de cada objeto no dict
        gavs = TbGav.objects.filter(tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=painel, tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')  # pesq de todas gavetas do painel
        for gav in gavs:
            carga = 0  # inicia no 0
            search_carga_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=gav)  # pesquisa primeiro em origem
            if search_carga_orig:
                carga = 1
            else:
                search_carga_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=gav)  # se n encontrou pega no destino
                if search_carga_dest:
                    carga = 1
                else:   # se não achou continua 0
                    carga = 0
            obj_gav['tb_gav_id'] = gav.tb_gav_id
            obj_gav['tb_gav_id_cub'] = gav.tb_gav_id_cub.tb_cub_nome
            obj_gav['tb_gav_nome'] = gav.tb_gav_nome
            obj_gav['tb_gav_reserve'] = gav.tb_gav_reserve
            obj_gav['carga'] = carga
            all_datas_with_lig[index] = obj_gav
            obj_gav = {}
            index += 1
        return Response(all_datas_with_lig)


class GavPerCub(APIView):
    @verify_acess_tool_a1pro('Gav-Cubs')
    def get(self, request, painel, cub):
        all_datas_with_lig = {}
        obj_gav = {}
        index = 0  # index de cada objeto no dict
        gavs = TbGav.objects.filter(tb_gav_id_cub__tb_cub_nome=cub, tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=painel, tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')
        for gav in gavs:
            carga = 0  # inicia no 0
            search_carga_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=gav)  # pesquisa primeiro em origem
            if search_carga_orig:
                carga = 1
            else:
                search_carga_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=gav)  # se n encontrou pega no destino
                if search_carga_dest:
                    carga = 1
                else:   # se não achou continua 0
                    carga = 0
            obj_gav['tb_gav_id'] = gav.tb_gav_id
            obj_gav['tb_gav_id_cub'] = gav.tb_gav_id_cub.tb_cub_nome
            obj_gav['tb_gav_nome'] = gav.tb_gav_nome
            obj_gav['tb_gav_reserve'] = gav.tb_gav_reserve
            obj_gav['carga'] = carga
            all_datas_with_lig[index] = obj_gav
            obj_gav = {}
            index += 1
        return Response(all_datas_with_lig)


class CubPerGav(APIView):

    @verify_acess_tool_a1pro('Gav-Cubs')
    def get(self, request, painel, gav):
        correct = []
        cub = TbCub.objects.filter(tb_cub_id_eq_ele__tb_eq_ele_tag=painel, tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')
        for obj_cub in cub:
            gavs = TbGav.objects.filter(tb_gav_id_cub=obj_cub)
            for obj_gav in gavs:
                if obj_gav.tb_gav_nome == gav:
                    correct.append(obj_cub)
                else:
                    pass
        search_serializer = TbCub.objects.filter(tb_cub_id=correct[0].pk)
        serializer = CubiculosSerializer(search_serializer, many=True)
        return Response(serializer.data)

class GavReserve(APIView):

    def post(self, request, pk):
        gavs = TbGav.objects.filter(tb_gav_nome=request.data['gav'], tb_gav_id_cub__tb_cub_nome=request.data['cub'], tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel'], tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')
        for gav in gavs:
            search_carga_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=gav)
            if search_carga_orig:
                return Response({'carga': 'Temos carga'})
            else:
                search_carga_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=gav)
                if search_carga_dest:
                    return Response({'carga': 'Temos carga'})
        serializer = GavetasSerializer(gavs, many=True)
        return Response(serializer.data)

    def put(self, request, pk):
        gav = TbGav.objects.filter(pk=pk)
        if gav:
            gav = gav[0]
            gav.tb_gav_reserve = request.data['reserve']
            gav.save()
            return Response({'sucess': 'Gaveta atualizada para reservada!!'})
        else:
            return Response({'error': 'Não localizado a Gaveta'})


class RegisterCubiculo(APIView):

    def post(self, request):
        verify_cub = TbCub.objects.filter(tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel'], tb_cub_id_eq_ele__tb_eq_ele_tipo='PN', tb_cub_nome=request.data['cub'])
        if verify_cub:
            return Response({'passa': 'Ja tem esse cubículo nesse painel!!'})
        else:
            search_fk_pn = TbEquipEletric.objects.filter(tb_eq_ele_tag=request.data['painel'], tb_eq_ele_tipo='PN')
            if search_fk_pn:
                fk = search_fk_pn[0]
                try:
                    register_cub = TbCub(tb_cub_nome=request.data['cub'], tb_cub_id_eq_ele=fk)
                    register_cub.save()
                    return Response({'success': 'Cubículo registrado com sucesso!!'})
                except:
                    return Response({'erro': 'Houve um erro ao Registrar o Cubículo'})
            else:
                return Response({'erro': 'Houve um erro ao procurar esse Painel'})

class RegisterGav(APIView):

    def post(self, request):
        search_cub = TbCub.objects.filter(tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel'], tb_cub_id_eq_ele__tb_eq_ele_tipo='PN', tb_cub_nome=request.data['cub'])
        if search_cub:
            cub = search_cub[0]
            search_gav = TbGav.objects.filter(tb_gav_id_cub=cub, tb_gav_nome=request.data['gav'])
            if search_gav:
                return Response({'erro': 'Essa Gaveta ja está cadastrada nesse cubículo'})
            else:
                try:
                    register_gav = TbGav(tb_gav_id_cub=cub, tb_gav_nome=request.data['gav'], tb_gav_reserve=int(request.data['reserve']))
                    register_gav.save()
                    return Response({'success': 'Gaveta registrada com sucesso'})
                except:
                    return Response({'erro': 'Houve um erro ao cadastrar essa Gaveta'})

class DeleteCub(APIView):

    def post(self, request):
        """
        Post para verificar se pode deletar o cubículo
        """
        search_gavs = TbGav.objects.filter(tb_gav_id_cub__tb_cub_nome=request.data['cub'], tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel'], tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')
        if search_gavs:
            for gav in search_gavs:
                search_lig_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=gav)
                if search_lig_orig:
                    return Response({'erro': 'Esse Cubículo tem gavetas com carga, tem certeza que deseja excluir ?'})
                else:
                    search_lig_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=gav)
                    if search_lig_dest:
                        return Response({'erro': 'Esse Cubículo tem gavetas com carga, tem certeza que deseja excluir ?'})
                    else:
                        if int(gav.tb_gav_reserve) == 1:
                            return Response(
                                {'reserve': 'Esse Cubículo tem gavetas reservadas, tem certeza que deseja excluir ?'})
                        else:
                            break
        else:
            return Response({'success': 'Pode remover'})
        return Response({'success': 'Pode remover'})

    def delete(self, request):
        """
        Função para deletar cubiculo e todos seus pertencentes se tiver
        """
        search_cub = TbCub.objects.filter(tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel_del'], tb_cub_id_eq_ele__tb_eq_ele_tipo='PN', tb_cub_nome=request.data['cub_del'])
        if search_cub:
            for cub in search_cub:
                try:
                    # sem filhos
                    cub.delete()
                except IntegrityError:
                    # com filhos
                    search_gavs = TbGav.objects.filter(tb_gav_id_cub__tb_cub_nome=request.data['cub_del'],
                                               tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=request.data[
                                                    'painel_del'],
                                               tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')
                    if search_gavs:
                        for gav in search_gavs:
                            search_lig_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=gav)
                            if search_lig_orig:
                                for lig in search_lig_orig:
                                    lig.delete()
                                gav.delete()
                            else:
                                search_lig_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=gav)
                                if search_lig_dest:
                                    for lig in search_lig_dest:
                                        lig.delete()
                                    gav.delete()
                                else:
                                    # se cair aqui é só por que ta como reservada
                                    gav.delete()
                        cub.delete()
                    else:
                        return Response({'erro': 'Não localizada as Gavetas para excluir também'})
        else:
            return Response({'erro': 'Não localizado o cubículo'})
        return Response({'success': 'Cubículo removido com sucesso!!'})

class DeleteGav(APIView):

    def post(self, request):
        search_gavs = TbGav.objects.filter(tb_gav_nome=request.data['gav'], tb_gav_id_cub__tb_cub_nome=request.data['cub'], tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel'], tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')
        if search_gavs:
            for gav in search_gavs:
                search_lig_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=gav)
                if search_lig_orig:
                    return Response({'carga': 'Temos uma carga nessa gaveta tem certeza que deseja excluir ?'})
                else:
                    search_lig_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=gav)
                    if search_lig_dest:
                        return Response({'carga': 'Temos uma carga nessa gaveta tem certeza que deseja excluir ?'})
                    else:
                        if gav.tb_gav_reserve == 1:
                            return Response({'reserve': 'Essa gaveta está reservada, tem certeza que seja excluir ?'})
                        else:
                            return Response({'success': 'Pode remover sem problemas'})
        else:
            return Response({'erro': 'Houve um erro ao tentar localizar essa Gaveta'})

    def delete(self, request):
        search_all_gavs_per_cub = TbGav.objects.filter(tb_gav_id_cub__tb_cub_nome=request.data['cub'], tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel'],
                                           tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')  # pesquisa todas as gavetas pertencentes ao cubiculo selecionado
        if len(search_all_gavs_per_cub) == 1:  # se encontrar somente 1 resultado
            try:  # tenta deletar
                search_all_gavs_per_cub[0].delete()
            except IntegrityError:  # se der erros é pq tem filhos
                search_carga_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=search_all_gavs_per_cub[0])  # procura filho aq
                if search_carga_orig:  # se achou, deletou
                    for gav in search_carga_orig:
                        gav.delete()
                else:  # se n achou, procurar em outro campo
                    search_carga_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=search_all_gavs_per_cub[0])
                    if search_carga_dest:  # se achar deleta
                        for gav in search_carga_dest:
                            gav.delete()
                    else:  # ai se não achar lascou
                        return Response({'erro': 'Houve um erro inesperado'})
            # se encontra somente uma gaveta, exclui o cubículo dela tbm
            search_cub = TbCub.objects.filter(tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel'],
                                              tb_cub_id_eq_ele__tb_eq_ele_tipo='PN',
                                              tb_cub_nome=request.data['cub'])  # procura cubiculo para remover ele juntamente com a gaveta
            if search_cub:  # se encontrar remove
                for cubs in search_cub:
                    cubs.delete()
                return Response({'success': 'Gaveta e Cubículo excluido com sucesso!!\nEra a ultima gaveta que pertencia ao cubículo, então assim excluindo juntamente o cubículo'})
            else:  # se não achar é erro
                return Response({'erro': 'Erro!!Cubículo não encontrado para remover junto a gaveta'})

        else:  # se tiver mais do que 1 resultado
            search_gavs = TbGav.objects.filter(tb_gav_nome=request.data['gav'],
                                               tb_gav_id_cub__tb_cub_nome=request.data['cub'],
                                               tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=request.data['painel'],
                                               tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tipo='PN')  # procura a gaveta selecionada
            if search_gavs:  # se encontrar
                for gav in search_gavs:
                    try:  # tenta deletar
                        gav.delete()
                    except IntegrityError:  # se der erro é pq tem filhos
                        search_lig_orig = TbLigacao.objects.filter(tb_lig_id_orig_gav=gav)  # procura filho nesse campo
                        if search_lig_orig:  # se encontrar remove
                            for lig in search_lig_orig:
                                lig.delete()
                            gav.delete()
                        else:  # se não encontrar naquele campo
                            search_lig_dest = TbLigacao.objects.filter(tb_lig_id_dest_gav=gav)
                            if search_lig_dest:
                                for lig in search_lig_dest:
                                    lig.delete()
                                gav.delete()
                            else:
                                gav.delete()
                return Response({'success': 'Gaveta excluida com sucesso'})
            else:
                return Response({'erro': 'Houve um erro ao procurar essa gaveta'})


class TipoPartida(APIView):
    @verify_acess_tool_a1pro('Tipo Partida')
    def get(self, request):
        tpartida = TbTipoPartida.objects.all()
        serializer = TipoPartidaSerializer(tpartida, many=True)
        return Response(serializer.data)

    def post(self, request):
        """
        Metodo de requisição post cadastra um novo Tipo de Partida no banco
        """
        serializer = TipoPartidaSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse({'success': True, 'data': 'Tipo de Partida cadastrado com sucesso!'})
        return JsonResponse({'success': False, 'error': 'Já existe um Tipo de Partida com este código.'})


class ManiTP(APIView):

    def put(self, request, pk):
        """
        Método de requisição put para atualizar o tipo de partida no banco
        """
        partida = TbTipoPartida.objects.filter(tb_tp_id=pk)
        if request.data['tb_tp_nome'] == partida[0].tb_tp_nome and request.data['tb_tp_desc'] == partida[
            0].tb_tp_desc and request.data['tb_tp_tipo'] == partida[0].tb_tp_tipo:
            return JsonResponse(
                {'success': False, 'error': 'Os valores de nome e descrição são iguais aos valores existentes.'})
        else:
            partida = TbTipoPartida.objects.filter(tb_tp_id=pk)
            if partida.exists():
                try:
                    register_tp = TbTipoPartida(tb_tp_id=partida[0].pk, tb_tp_nome=request.data['tb_tp_nome'],
                                                tb_tp_desc=request.data['tb_tp_desc'], tb_tp_tipo=request.data['tb_tp_tipo'] )
                    register_tp.save()
                    return JsonResponse({'success': True, 'data': 'Alterado!'})
                except:
                    return JsonResponse({'success': False, 'error': 'Ocorreu um erro.'})

    def delete(self, request, pk):
        tp = TbTipoPartida.objects.get(pk=pk)
        try:
            tp.delete()
            return Response({'success': 'Tipo de Partida removido com sucesso'})
        except IntegrityError:
            return Response({'erro': f'Não podemos excluir esse Tipo de partida pois temos um motor associado a ele!!'})

class MotorStatus(APIView):
    @verify_acess_tool_a1pro('Motor status')
    def get(self, request):
        status = TbStatus.objects.all()
        serializer = StatusSerializer(status, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = StatusSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'success': 'Adicionado com sucesso!!'})
        return Response({'erro': 'O código já existe. Tente novamente!!'})

class ManiStatus(APIView):

    def put(self, request, id):
        stt = TbStatus.objects.get(pk=id)
        serializer = StatusSerializer(stt, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'success': 'Status atualizado com sucesso!!'})
        return Response({'erro': 'Houve um erro ao atualizar o Status, verifique se esse novo código já está cadastrado no sistema e tente novamente!!'})

    def delete(self, request, id):
        tp = TbStatus.objects.get(pk=id)
        try:
            tp.delete()
            return Response({'success': 'Status removido com sucesso'})
        except IntegrityError:
            return Response({'erro': f'Não podemos excluir esse status pois temos um equipamento elétrico associado a ele!!'})


class AllPersonsA1ProControl(APIView):

    def get(self, request, os):
        obj_hierarchy_gerent = TbLevelHierarchy.objects.get(tb_lh_type_user='GERENTE DE DISCIPLINA')
        all_datas_for_return = {}
        all_datas_for_return['persons'] = {obj.tb_to_ac_id_per.tb_per_id: obj.tb_to_ac_id_per.tb_per_name for obj in TbToolAccess.objects.filter(tb_to_ac_id_tool__tb_tool_name='A1Pro') if not
                                           TbControlUsers.objects.filter(tb_control_id_person=obj.tb_to_ac_id_per.tb_per_id, tb_control_id_hierarchy=obj_hierarchy_gerent)}
        all_datas_for_return['hierarchy'] = {obj.tb_lh_id: obj.tb_lh_type_user for obj in TbLevelHierarchy.objects.all() if obj.tb_lh_type_user != 'GERENTE DE DISCIPLINA'}
        all_datas_for_return['hierarchys_per_person'] = {obj.tb_control_id_person: obj.tb_control_id_hierarchy.pk for obj in TbControlUsers.objects.filter(tb_control_id_os__tb_os_p_num=os)}
        return Response(all_datas_for_return)

    def post(self, request, os):
        datas_request = json.loads(request.data['all_datas'])
        obj_os = TbOsProjeto.objects.get(tb_os_p_num=os)
        obj_hierarchy = TbLevelHierarchy.objects.get(tb_lh_id=datas_request['id_hierarchy'])
        obj_person = TbPerson.objects.get(tb_per_id=datas_request['id_person'])
        verify_if_exists = TbControlUsers.objects.filter(tb_control_id_person=datas_request['id_person'], tb_control_id_os=obj_os)
        if verify_if_exists:
            obj_control_user = verify_if_exists[0]
            obj_control_user.tb_control_id_hierarchy = obj_hierarchy
            obj_control_user.save()
            return Response({'Sucesso': f'{obj_person.tb_per_name} atualizado(a) para a hierarquia {obj_hierarchy.tb_lh_type_user}'})
        else:
            register_hierarchy = TbControlUsers(tb_control_id_person=datas_request['id_person'], tb_control_id_hierarchy=obj_hierarchy, tb_control_id_os=obj_os)
            register_hierarchy.save()
            return Response({'Sucesso': f'{obj_person.tb_per_name} registrado(a) para a hierarquia {obj_hierarchy.tb_lh_type_user}'})


class ClasseIsol(APIView):
    @verify_acess_tool_a1pro('Classe de Isolação')
    def get(self, request, os):
        """
        Manda todos os dados que precisamos nos selects de classe de isolação
        """
        all_datas_for_return = {}
        all_datas_for_return['funcaoOS'] = {obj.tb_fos_id: obj.tb_fos_id_fg.tb_fg_nome for obj in TbFuncaoOs.objects.filter(tb_fos_id_os__tb_os_p_num=os)}
        classe_isol = {'id': [], 'type': [], 'class_isol': []}
        for obj in TbClasseIsol.objects.all():
            classe_isol['id'].append(obj.pk)
            classe_isol['type'].append(obj.tb_ci_type)
            classe_isol['class_isol'].append(obj.tb_ci_id_list.tb_list_ci_desc)
        all_datas_for_return['CI'] = classe_isol
        all_datas_for_return['isol'] = {obj.pk: obj.tb_isol_material for obj in TbIsol.objects.all()}
        return Response(all_datas_for_return)

    def post(self, request, os):
        """
        Faz as amarrações da Função com a classe de isolação
        """
        datas = json.loads(request.data['datas'])
        morrings = datas['morrings']
        func_os = datas['fos']
        msg_return = create_morring_ci(func_os, morrings, os)
        return Response({'SUCESSO': msg_return})


class MorringsCI(APIView):

    def get(self, request, id_func_os):
        """
        Mandando todas amarrações pro front quando o usuario seleciona uma função
        """
        ObjFuncOs = TbFuncaoOs.objects.get(pk=id_func_os)
        morrings = [{'type': ObjClassIsolIsol.tb_ci_iso_id_ci.tb_ci_type, 'isol': ObjClassIsolIsol.tb_ci_iso_id_iso.pk,
                     'class_isol': ObjClassIsolIsol.tb_ci_iso_id_ci.pk} for ObjClassIsolIsol in
                    TbClasseIsolIsol.objects.filter(tb_ci_iso_id_fos=ObjFuncOs)]
        return Response({'all_datas': morrings})


class FormacaoCabos(APIView):
    @verify_acess_tool_a1pro('Formação dos Cabos')
    def get(self, request, os):
        funcs_os = [{'id': obj.pk, 'name_func': obj.tb_fos_id_fg.tb_fg_nome, 'desc_func': obj.tb_fos_id_fg.tb_fg_desc} for obj in TbFuncaoOs.objects.filter(tb_fos_id_os__tb_os_p_num=os)]
        return Response({'funcs': funcs_os})

    def post(self, request, os):
        datas = json.loads(request.data['datas'])
        form_cab = create_form_cabo(datas['func'], datas['NT'], datas['BT'], datas['MT'], datas['multipol'], os)
        return Response({'msg_return': form_cab})


class AllCabosFormados(APIView):
    @verify_acess_tool_a1pro('Formação dos Cabos')
    def get(self, request, id_func_os):
        objtao = {}
        ObjFuncOs = TbFuncaoOs.objects.get(pk=id_func_os)
        SearchFormacaoCabo = TbFormacaoCabo.objects.filter(tb_formacao_id_fos=ObjFuncOs)
        if SearchFormacaoCabo:
            obj = SearchFormacaoCabo[first_element_queryset]
            objtao = {'id': obj.pk, 'n_or_t': obj.tb_formacao_n_or_t, 'selected_bt': obj.tb_formacao_selected_bt,
                      'pot_bt': obj.tb_formacao_pot_bt, 'sec_bt': obj.tb_formacao_sec_bt,
                      'selected_mt': obj.tb_formacao_selected_mt,
                      'pot_mt': obj.tb_formacao_pot_mt, 'sec_mt': obj.tb_formacao_sec_mt,
                      'impar': obj.tb_formacao_cab_impares, 'par': obj.tb_formacao_cab_pares,
                      'desc': obj.tb_formacao_id_fos.tb_fos_id_fg.tb_fg_desc}
        return Response({'ObjReturn': objtao})


class AcessOsinFTag(APIView):

     @verify_acess_tool_a1pro('Critério Formação TAG')
     def get(self, request, os):
        all_objs = {obj.pk: obj.tb_acess_os_id_acess.tb_acess_nome for obj in TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p__tb_os_p_num=os)}
        return Response(all_objs)


class SinaisOsinFTag(APIView):

    @verify_acess_tool_a1pro('Critério Formação TAG')
    def get(self, request, os):
        all_objs = {obj.pk: obj.tb_sos_id_sinais.tb_sinais_nome for obj in TbSinaisOs.objects.filter(tb_sos_id_os_p__tb_os_p_num=os)}
        return Response(all_objs)


class AllPersonsAcessA1pro(APIView):

    def get(self, request):
        obj_hierarchy_gerent = TbLevelHierarchy.objects.get(tb_lh_type_user='GERENTE DE DISCIPLINA')
        all_persons = {}
        all_persons['persons'] = {obj.tb_to_ac_id_per.tb_per_id: obj.tb_to_ac_id_per.tb_per_name for obj in TbToolAccess.objects.filter(tb_to_ac_id_tool__tb_tool_name='A1Pro') if not
                                  TbControlUsers.objects.filter(tb_control_id_person=obj.tb_to_ac_id_per.tb_per_id, tb_control_id_hierarchy=obj_hierarchy_gerent)}
        all_persons['gerents'] = {obj.tb_control_id_person: TbPerson.objects.get(tb_per_id=obj.tb_control_id_person).tb_per_name for obj in TbControlUsers.objects.filter(tb_control_id_hierarchy__tb_lh_type_user='GERENTE DE DISCIPLINA')}
        return Response(all_persons)

    def post(self, request):
        id_person = request.data['id_person']
        obj_hierarchy = TbLevelHierarchy.objects.get(tb_lh_type_user='GERENTE DE DISCIPLINA')
        verify_person_gerent = TbControlUsers.objects.filter(tb_control_id_person=id_person, tb_control_id_hierarchy=obj_hierarchy)
        pick_obj_person = TbPerson.objects.get(tb_per_id=id_person)
        if verify_person_gerent:
            msg_return = f'{pick_obj_person.tb_per_name} ja é gestor(a) da disciplina!!'
        else:
            register_control_user = TbControlUsers(tb_control_id_person=id_person, tb_control_id_hierarchy=obj_hierarchy)
            register_control_user.save()
            msg_return = f'{pick_obj_person.tb_per_name} registrado como gestor(a) da disciplina!!'
        return Response({'return': msg_return})

    def delete(self, request):
        id_person = request.data['id_person']
        obj_hierarchy = TbLevelHierarchy.objects.get(tb_lh_type_user='GERENTE DE DISCIPLINA')
        pick_obj_for_delete = TbControlUsers.objects.get(tb_control_id_hierarchy=obj_hierarchy, tb_control_id_person=id_person)
        pick_obj_for_delete.delete()
        pick_obj_person = TbPerson.objects.get(tb_per_id=id_person)
        return Response({'return': f'{pick_obj_person.tb_per_name} não é mais um gerente da disciplina!!'})


class AcessEquipOs(APIView):

    def get(self, request):
        IdEqp = request.GET['IdEqp']
        AcessInEquip = {}
        if IdEqp:
            ObjEqp = TbEquipEletric.objects.get(pk=IdEqp)
            SeachAcessInEquip = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=ObjEqp)
            if SeachAcessInEquip:
                AcessInEquip = {obj.tb_ace_eqp_id_acess_os.pk: obj.tb_ace_eqp_id_acess_os.tb_acess_os_id_acess.tb_acess_nome for obj in SeachAcessInEquip}
        AllAcessInOs = {obj.pk: obj.tb_acess_os_id_acess.tb_acess_nome for obj in TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p__tb_os_p_num=request.COOKIES['OS'])}
        return Response({'AllAcess': AllAcessInOs, 'AcessInEquip': AcessInEquip})


class DatasEqpDest(APIView):

    def get(self, request, id_eqp):
        Eqp = TbEquipEletric.objects.get(pk=id_eqp)
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        AreaEqp, SubAreaEqp = find_area_sub_area_by_os_tag(ObjOs, Eqp.tb_eq_ele_tag)
        Status = Eqp.tb_eq_ele_id_stt.tb_stt_nome
        AuxNames = {}
        if Eqp.tb_eq_ele_tipo == 'PN' or Eqp.tb_eq_ele_tipo == 'CA' or Eqp.tb_eq_ele_tipo == 'TR':
            AuxNames = {obj_aux.tb_ali_aux_id_tali.tb_tali_nome: obj_aux.tb_ali_aux_tensao for obj_aux in TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=Eqp) if obj_aux.tb_ali_aux_id_tali.tb_tali_nome != 'PRIN'}
        return Response({'DatasEqp': {'tensao': Eqp.tb_eq_ele_tensao, 'area': AreaEqp, 'subarea': SubAreaEqp, 'status': Status, 'auxiliares': AuxNames}})


class LigEqps(APIView):

    def put(self, request):
        DatasFront = json.loads(request.data['data'])
        OsNum = request.COOKIES['OS']
        msg_return = make_a_call_eqps(DatasFront['Destino'], DatasFront['Origem'], DatasFront['Func'], DatasFront['SinalAcess'], OsNum, DatasFront['IdLig'], DatasFront['gera_cabo_lig'])
        return Response(msg_return)

    def post(self, request):
        DatasFront = json.loads(request.data['data'])
        OsNum = request.COOKIES['OS']
        msg_return = create_lig(DatasFront['Destino'], DatasFront['Origem'], DatasFront['Func'],
                                      DatasFront['SinalAcess'], OsNum, DatasFront['IdLig'], DatasFront['gera_cabo_lig'])
        return Response(msg_return)


class LigEqpsFunc(APIView):

    def get(self, request, id_equip):
        AcessSinal = request.GET['Type']
        DatasReturn = {'SINAL': '', 'ACESSORIO': '', 'ALIMENTACAO': ''}
        if AcessSinal == 'SINAL':
            DatasReturn['SINAL'] = {obj.pk: obj.tb_sos_id_sinais.tb_sinais_nome for obj in TbSinaisOs.objects.filter(tb_sos_id_os_p__tb_os_p_num=request.COOKIES['OS'])}
        elif AcessSinal == 'ACESSORIO':
            Equip = TbEquipEletric.objects.get(pk=id_equip)
            DatasReturn['ACESSORIO'] = {obj.tb_ace_eqp_id_acess_os.tb_acess_os_id: obj.tb_ace_eqp_id_acess_os.tb_acess_os_id_acess.tb_acess_nome for obj in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=Equip)}
        else:
            ...
        return Response({'finish': DatasReturn})


class TiposAlimentacao(APIView):

    def get(self, request):
        AllTiposAli = {obj.pk: obj.tb_tali_nome for obj in TbTipoAlimentacao.objects.all()}
        return Response({'TiposAli': AllTiposAli})

    def post(self, request):
        StrSearch = request.data['DataSearch']
        TipoAliFiltered = {obj.pk: obj.tb_tali_nome for obj in TbTipoAlimentacao.objects.filter(tb_tali_nome__icontains=StrSearch)}
        return Response({'TiposAliFiltered': TipoAliFiltered})


class DatasTipoAlimentacaoSelected(APIView):

    def get(self, request, id):
        ObjTipoAli = TbTipoAlimentacao.objects.get(pk=id)
        ObjFormatReturn = {'Codigo': ObjTipoAli.tb_tali_nome, 'Desc': ObjTipoAli.tb_tali_desc}
        return Response({'DatasTipoAli': ObjFormatReturn})

    def delete(self, request, id):
        ObjTipoAli = TbTipoAlimentacao.objects.get(pk=id)
        ObjTipoAli.delete()
        return Response({'return': 'Tipo de alimentação removido com sucesso!!'})


class CreateOrUpdateTipoAli(APIView):

    def post(self, request):
        DatasForms = json.loads(request.data['AllDatas'])
        try:
            if len(DatasForms['Selected'])>0:
                ObjTipoAli = TbTipoAlimentacao.objects.get(pk=DatasForms['Selected'][0])
                ObjTipoAli.tb_tali_nome = DatasForms['Cod']
                ObjTipoAli.tb_tali_desc = DatasForms['Desc']
                Keyword = 'Atualizado'
            else:
                ObjTipoAli = TbTipoAlimentacao(tb_tali_nome=DatasForms['Cod'], tb_tali_desc=DatasForms['Desc'])
                Keyword = 'Criado'
            ObjTipoAli.save()
            msg_return = f'Tipo de Alimentação {Keyword} com sucesso!!'
        except IntegrityError:
            msg_return = 'Houve erro ao criar o Tipo de Alimentação pois ja temos uma com esse Código'
        return Response({'return': msg_return})


class WorkingWithTiposAli(APIView):

    def get(self, request, id_eqp):
        ObjEqp = TbEquipEletric.objects.get(pk=id_eqp)
        TipoAliEqp = {obj_alim.tb_ali_aux_id_tali.pk: obj_alim.tb_ali_aux_id_tali.tb_tali_nome for obj_alim in TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=ObjEqp) if obj_alim.tb_ali_aux_id_tali.tb_tali_nome != 'PRIN'}
        AllTiposAli = {obj.pk: obj.tb_tali_nome for obj in TbTipoAlimentacao.objects.all() if obj.tb_tali_nome != 'PRIN' if not obj.pk in list(TipoAliEqp.keys())}
        return Response({'AllTiposAli': AllTiposAli, 'TipoAliEqp': TipoAliEqp})


class RegisterOrDeleteTiposAliInEqp(APIView):

    def get(self, request, id_tipo_ali, id_eqp):
        ObjTipoAli = TbTipoAlimentacao.objects.get(pk=id_tipo_ali)
        ObjEqp = TbEquipEletric.objects.get(pk=id_eqp)
        RegisterAux = TbAlimentacaoAux(tb_ali_aux_id_eq_ele=ObjEqp, tb_ali_aux_id_tali=ObjTipoAli)
        RegisterAux.save()
        return Response({'return': f'Tipo de Alimentação registrado no equipamento: {ObjEqp.tb_eq_ele_tag}'})

    def delete(self, request, id_tipo_ali, id_eqp):
        ObjTipoAli = TbTipoAlimentacao.objects.get(pk=id_tipo_ali)
        ObjEqp = TbEquipEletric.objects.get(pk=id_eqp)
        ObjAux = TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=ObjEqp, tb_ali_aux_id_tali=ObjTipoAli)
        ObjAux.delete()
        search_ligs = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=ObjEqp, tb_lig_id_tali=ObjTipoAli)
        if search_ligs:
            for ObjLig in search_ligs:
                ObjLig.delete()
        return Response({'return': f'Tipo de Alimentação deletada do equipamento: {ObjEqp.tb_eq_ele_tag}'})