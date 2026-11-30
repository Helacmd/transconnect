from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from config.permissions import IsOwnerEntrepriseOrAdmin, IsTransporteur

from .models import Offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    queryset = Offre.objects.all().order_by('-created_at')
    serializer_class = OffreSerializer
    owner_role = 'transporteur'
    owner_field = 'transporteur'

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsTransporteur()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(transporteur=self.request.user.entreprise)

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return self.queryset.none()
        if user.role == 'administrateur':
            return self.queryset.all()
        entreprise = getattr(user, 'entreprise', None)
        if entreprise is None:
            return self.queryset.none()
        if user.role == 'transporteur':
            return self.queryset.filter(transporteur=entreprise)
        if user.role == 'chargeur':
            return self.queryset.filter(expedition__entreprise=entreprise)
        return self.queryset.none()
