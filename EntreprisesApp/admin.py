from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Entreprise, Utilisateur
from VehiculesApp.models import Vehicule


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    # on réutilise UserAdmin (mot de passe haché, formulaires de création et de changement inclus)
    fieldsets = UserAdmin.fieldsets + (
        ("Profil", {"fields": ("role", "telephone")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Profil", {"fields": ("email", "role", "telephone")}),
    )
    list_display = ("user_id", "username", "email", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("username", "email", "user_id")
    ordering = ("-created_at",)


class VehiculeInline(admin.TabularInline):
    model = Vehicule
    extra = 0
    fields = ('immatriculation', 'type_vehicule', 'capacite_kg', 'disponible')


@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ('raison_sociale', 'matricule_fiscal', 'type_entreprise', 'gerant', 'created_at')
    list_filter = ('type_entreprise',)
    search_fields = ('raison_sociale', 'matricule_fiscal')
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    list_per_page = 25
    autocomplete_fields = ('gerant',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Identité', {'fields': ('raison_sociale', 'matricule_fiscal', 'type_entreprise')}),
        ('Coordonnées', {'fields': ('adresse', 'gerant')}),
        ('Suivi', {'fields': ('created_at', 'updated_at')}),
    )
    inlines = [VehiculeInline]