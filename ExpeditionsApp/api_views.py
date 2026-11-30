from .models import Expedition
from .serializers import ExpeditionSerializer
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from OffresApp.serializers import OffreSerializer

from rest_framework.permissions import IsAuthenticated
from config.permissions import IsChargeur, IsOwnerEntrepriseOrAdmin

class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.all().order_by('-created_at')
    serializer_class = ExpeditionSerializer
    owner_role = 'chargeur'

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsChargeur()]
        if self.action in ('update', 'partial_update', 'destroy', 'offres'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(entreprise=self.request.user.entreprise)
    @action(detail=True, methods=['get'])
    def offres(self, request, pk=None):
        queryset = self.get_object().offres.order_by('-created_at')
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = OffreSerializer(page, many=True, context=self.get_serializer_context())
            return self.get_paginated_response(serializer.data)
        serializer = OffreSerializer(queryset, many=True, context=self.get_serializer_context())
        return Response(serializer.data)
