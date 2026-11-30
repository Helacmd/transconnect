#conversion du et vers json
from  rest_framework import serializers
from .models import Offre

class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model=Offre
        fields='__all__'
        read_only_fields=['updated_at','created_at', 'transporteur']

    def validate(self, attrs):
        user = self.context['request'].user
        if self.instance is None:
            entreprise_id = user.entreprise.pk
            vehicule = attrs['vehicule']
        else:
            entreprise_id = self.instance.transporteur_id
            vehicule = attrs.get('vehicule', self.instance.vehicule)
        if vehicule.entreprise_id != entreprise_id:
            raise serializers.ValidationError({
                'vehicule': "Le v?hicule doit appartenir ? l'entreprise de l'offre.",
            })
        if 'statut' in attrs and user.role != 'administrateur':
            statut = self.instance.statut if self.instance else 'proposee'
            if attrs['statut'] != statut:
                raise serializers.ValidationError({'statut': "Le statut ne peut pas ?tre modifi?."})
        return attrs
