#conversion du et vers json
from  rest_framework import serializers
from .models import Entreprise

class EntrepriseSerializer(serializers.ModelSerializer):
    class Meta:
        model=Entreprise
        fields='__all__'
        read_only_fields=['updated_at','created_at','matricule_fiscal']
        