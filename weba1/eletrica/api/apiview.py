from ..models import TbAcessorios, TbFuncaoGeral
from .serializers import AcessorioSerializer, FuncaoSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import Http404

class Acessorios(APIView):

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
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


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
        acessorio = TbAcessorios.objects.get(pk=pk)
        serializer = AcessorioSerializer(acessorio, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None):
        """
        Método de requisição delete exclui o acessorio do banco
        """
        acessorio = self.get_object(pk)
        acessorio.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class Funcao(APIView):

    def get(self, request):
        funcao = TbFuncaoGeral.objects.all()
        serializer = FuncaoSerializer(funcao, many=True)
        return Response(serializer.data)

    def post(self, request):
        """
        Metodo de requisição post cadastra um novo acessorio no banco
        """
        serializer = FuncaoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ManipulingFunc(APIView):

    def get_object(self, pk):
        """
        Pega aqui o objeto no banco de acordo com a primary key
        """
        try:
            return TbFuncaoGeral.objects.get(pk=pk)
        except TbAcessorios.DoesNotExist:
            raise Http404

    def put(self, request, pk):
        """
        Método de requisição put para atualizar o acessorio no banco
        """
        funcao = TbFuncaoGeral.objects.get(pk=pk)
        serializer = FuncaoSerializer(funcao, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        """
        Método de requisição delete exclui o acessorio do banco
        """
        funcao = self.get_object(pk)
        funcao.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
