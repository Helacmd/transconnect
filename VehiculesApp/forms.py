from django import forms
from .models import Vehicule

class VehiculeForm(forms.ModelForm):
    class Meta:
        model = Vehicule
        # entreprise : jamais fournie par le client (fixée dans la vue avec request.user)
        fields = ['immatriculation', 'type_vehicule', 'capacite_kg', 'disponible']