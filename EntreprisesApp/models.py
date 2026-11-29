from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator,RegexValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
def validate_email(value):
    if not value:
        raise ValidationError("l'adress email est obligatoire")#you can replace this with blank=False below
    if not value.lower().endswith('@gmail.com'):
         raise ValidationError("Domaine invalid")
# Create your models here.
#notre propre classe utilisateur 121relation
class Utilisateur(AbstractUser):
    user_id = models.CharField(max_length=8, primary_key=True, editable=False)
    email = models.EmailField(validators=[validate_email],unique = True)
    telephone = models.CharField(max_length=15, null=True, blank=True)
    role = models.CharField(max_length=20, choices=[
       ('chargeur', 'Chargeur'),
       ('transporteur', 'Transporteur'),
       ('administrateur', 'Administrateur')
       ],default="transporteur")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @classmethod
    def _generate_user_id(cls):
        annee = timezone.now().strftime('%y')
        prefixe = f"{annee}user"
        dernier = cls.objects.filter(user_id__startswith=prefixe).order_by('-user_id').first()
        compteur = int(dernier.user_id[-2:]) + 1 if dernier else 0
        if compteur > 99:
            raise ValidationError("Limite d'utilisateurs atteinte pour cette année")
        return f"{prefixe}{compteur:02d}"

    def save(self, *args, **kwargs):
        if not self.user_id:
            self.user_id = self._generate_user_id()
        # un administrateur (créé par un autre admin) doit pouvoir entrer dans /admin/
        if self.role == 'administrateur':
            self.is_staff = True
            self.is_superuser = True
        super().save(*args, **kwargs)
#classe entreprise
class Entreprise(models.Model):
    raison_sociale = models.CharField(max_length=200,null=False,blank=False)
    matricule_fiscale_validator=RegexValidator(regex=r'^\d{7}[/ -]?[A-Za-z][/ -]?[ABDNPEabdnpe][/ -]?[MPCNEmpcne][/ -]?\d{3}$',
                                               message="Format non conforme")
    matricule_fiscal = models.CharField(max_length=17,blank=False,unique=True,validators=[matricule_fiscale_validator])
    adresse = models.TextField(validators=[MinLengthValidator(20,"l'adresse doit contenir au min 20 caracteres")])
    type_entreprise = models.CharField(max_length=100,choices=[
        ('chargeur', 'Chargeur'),
        ('transporteur', 'Transporteur'),
        ])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    #les relations sont bidirectionnelles on peut acceder a les deux tabs selon 
    gerant = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='entreprise')
    def __str__(self):
        return self.raison_sociale