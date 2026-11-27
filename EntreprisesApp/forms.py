from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import Entreprise

Utilisateur = get_user_model()


class EntrepriseForm(forms.ModelForm):
    class Meta:
        model = Entreprise
        # 'gerant' retiré : il est fixé automatiquement dans la vue (utilisateur connecté)
        fields = [
            'raison_sociale',
            'matricule_fiscal',
            'type_entreprise',
            'adresse',
        ]


class InscriptionForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        fields = [
            'username',
            'email',
            'telephone',
            'role',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # on ne peut pas s'inscrire comme administrateur
        self.fields['role'].choices = [
            c for c in self.fields['role'].choices if c[0] != 'administrateur'
        ]


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = [
            'username',
            'email',
            'telephone',
        ]