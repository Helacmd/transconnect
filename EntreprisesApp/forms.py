from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import Entreprise

Utilisateur = get_user_model()


class EntrepriseForm(forms.ModelForm):
    class Meta:
        model = Entreprise
        # 'gerant' retiré : il est fixé côté serveur à partir de request.user
        fields = [
            'raison_sociale',
            'matricule_fiscal',
            'type_entreprise',
            'adresse',
        ]


class InscriptionForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        # role, is_staff et is_superuser ne doivent jamais apparaître ici
        fields = ('username', 'email', 'telephone')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = [
            'username',
            'email',
            'telephone',
        ]