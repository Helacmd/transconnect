from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, AdminUserCreationForm
from .models import Entreprise, Utilisateur
from VehiculesApp.models import Vehicule


class UtilisateurChangeFormAdmin(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = Utilisateur


class UtilisateurCreationFormAdmin(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = Utilisateur
        fields = ('username', 'email', 'telephone', 'role')


# UserAdmin : le mot de passe est haché correctement (avec ModelAdmin il était stocké en clair)
@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    form = UtilisateurChangeFormAdmin
    add_form = UtilisateurCreationFormAdmin
    list_display = ('user_id', 'username', 'email', 'role', 'is_active', 'created_at')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'user_id')
    list_editable = ('role',)
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    list_per_page = 25
    readonly_fields = ('user_id', 'created_at', 'updated_at')
    fieldsets = (
        ('Connexion', {'fields': ('username', 'password')}),
        ('Informations', {'fields': ('email', 'first_name', 'last_name', 'telephone', 'role')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Suivi', {'fields': ('user_id', 'created_at', 'updated_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'telephone', 'role', 'usable_password', 'password1', 'password2'),
        }),
    )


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