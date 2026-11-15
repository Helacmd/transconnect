from django import forms
from .models import Expedition
class ExpeditionForm(forms.ModelForm):
    class Meta:
        model=Expedition
        fields=['ville_depart','ville_arrivee','poids_kg','date_souhaitee','description','entreprise']
        widgets={'date_souhaitee':forms.DateInput(attrs={'type':'date'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['entreprise'].queryset = self.fields['entreprise'].queryset.filter(type_entreprise='chargeur')
