from ..models import TbAcessorios
from .serializers import AcessorioSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import Http404

class Acessorios(APIView):

    def get(self, request, format=None):
        acessorios = TbAcessorios.objects.all()
        serializer = AcessorioSerializer(acessorios, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        serializer = AcessorioSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ManipulingAcessorios(APIView):

    def get_object(self, pk):
        try:
            return TbAcessorios.objects.get(pk=pk)
        except TbAcessorios.DoesNotExist:
            raise Http404

    def put(self, request, pk, format=None):
        acessorio = TbAcessorios.objects.get(pk=pk)
        print(request.data)
        serializer = AcessorioSerializer(acessorio, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None):
        acessorio = self.get_object(pk)
        acessorio.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)