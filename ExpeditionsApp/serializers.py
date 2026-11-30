#conversion du et vers json
from  rest_framework import serializers
from .models import Expedition
from django.utils import timezone

class ExpeditionSerializer(serializers.ModelSerializer):
    class Meta:
        model=Expedition
        fields='__all__'
        read_only_fields=['updated_at','created_at','reference', 'entreprise']
        def validate_date_souhaitee(self,value):
            if value<timezone.now().date():
                raise serializers.validationError('la date soihaitee ne peut pas etre dans le passee')
            return value