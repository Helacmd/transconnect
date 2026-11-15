from django import forms
from .models import Offre

class OffreForm(forms.ModelForm):
    class Meta:
        model = Offre
        fields = ['prix', 'delai_jours', 'statut', 'expedition', 'transporteur', 'vehicule']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['transporteur'].queryset = self.fields['transporteur'].queryset.filter(type_entreprise='transporteur')
