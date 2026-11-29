from django import forms
from .models import Offre

class OffreForm(forms.ModelForm):
    class Meta:
        model = Offre
        # transporteur et statut : jamais fournis par le client
        fields = ['expedition', 'vehicule', 'prix', 'delai_jours']