#views
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponse
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView,
)

from ExpeditionsApp.models import Expedition
from OffresApp.models import Offre
from .forms import EntrepriseForm, InscriptionForm, ProfileForm
from .mixins import ChargeurRequisMixin, TransporteurRequisMixin
from .models import Entreprise, Utilisateur


def est_admin(user):
    # un seul endroit pour décider qui est administrateur
    return user.is_staff or user.role == 'administrateur'


def home(request):
    return HttpResponse("Welcome to the Entreprises App!")


# Inscription
class InscriptionView(CreateView):
    form_class = InscriptionForm
    template_name = 'registration/inscription.html'
    # Après l'inscription : création de l'entreprise
    success_url = reverse_lazy('entreprises:ajouter')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('entreprises:liste')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)   # crée l'utilisateur (self.object)
        login(self.request, self.object)      # ouvre directement sa session
        return response


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = Utilisateur
    form_class = ProfileForm
    template_name = 'entreprises/profile.html'
    success_url = reverse_lazy('entreprises:profil')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Votre profil a été mis à jour.")
        return super().form_valid(form)


# Suppression du compte de l'utilisateur connecté
@login_required
def supprimer_compte(request):
    if request.method == 'POST':
        utilisateur = Utilisateur.objects.get(pk=request.user.pk)
        logout(request)
        utilisateur.delete()
        return redirect('login')
    return render(request, 'entreprises/confirm_delete.html', {'object': request.user})


# Mixin : seul le gérant (ou un admin) peut modifier / supprimer
class GerantOuAdminMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        entreprise = self.get_object()
        return (
            user.is_superuser
            or user.role == 'administrateur'
            or entreprise.gerant_id == user.pk
        )


# Liste / Détail
@login_required
def liste_entreprises(request):
    entreprises = Entreprise.objects.select_related('gerant').order_by('raison_sociale')
    return render(request, 'entreprises/liste.html', {'entreprises': entreprises})


class EntrepriseListView(LoginRequiredMixin, ListView):
    model = Entreprise
    template_name = 'entreprises/liste.html'
    context_object_name = 'entreprises'
    ordering = ['raison_sociale']

    def get_queryset(self):
        return Entreprise.objects.select_related('gerant').order_by('raison_sociale')


@login_required
def detail_entreprise(request, pk):
    entreprise = get_object_or_404(
        Entreprise.objects.select_related('gerant'), pk=pk
    )
    expeditions = Expedition.objects.filter(entreprise=entreprise).order_by('-created_at')
    return render(request, 'entreprises/detail.html', {
        'object': entreprise,
        'entreprise': entreprise,
        'expeditions': expeditions,
    })


class EntrepriseDetailView(LoginRequiredMixin, DetailView):
    model = Entreprise
    template_name = 'entreprises/detail.html'
    context_object_name = 'entreprise'

    def get_queryset(self):
        return Entreprise.objects.select_related('gerant')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['expeditions'] = self.object.expeditions.order_by('-created_at')
        return ctx

# Création / Modification / Suppression

class EntrepriseCreateView(LoginRequiredMixin, CreateView):
    model = Entreprise
    template_name = 'entreprises/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('entreprises:liste')

    def dispatch(self, request, *args, **kwargs):
        # OneToOne : un utilisateur ne peut gérer qu'une seule entreprise
        if request.user.is_authenticated and hasattr(request.user, 'entreprise'):
            return redirect('entreprises:detail', pk=request.user.entreprise.pk)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        # utilisateur : jamais choisi par le client
        user = self.request.user
        form.instance.gerant = user
        response = super().form_valid(form)
        # le rôle suit le type d'entreprise choisi (sauf pour un administrateur)
        if not est_admin(user):
            user.role = form.instance.type_entreprise
            user.save(update_fields=['role', 'updated_at'])
        return response


class EntrepriseUpdateView(GerantOuAdminMixin, UpdateView):
    model = Entreprise
    template_name = 'entreprises/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('entreprises:liste')


class EntrepriseDeleteView(GerantOuAdminMixin, DeleteView):
    model = Entreprise
    template_name = 'entreprises/confirm_delete.html'
    success_url = reverse_lazy('entreprises:liste')

# Page d'entrée du site : visiteur -> login ; connecté -> redirection selon son rôle
def accueil(request):
    if not request.user.is_authenticated:
        return redirect('login')
    return redirect('apres_connexion')


# Après la connexion : chaque utilisateur arrive sur son espace
@login_required
def apres_connexion(request):
    user = request.user
    if est_admin(user):
        return redirect('admin:index')
    entreprise = getattr(user, 'entreprise', None)
    if entreprise is None:
        # compte sans entreprise : il doit d'abord la créer
        return redirect('entreprises:ajouter')
    if entreprise.type_entreprise == 'chargeur':
        return redirect('entreprises:dashboard_chargeur')
    return redirect('entreprises:dashboard_transporteur')


# Tableaux de bord
class DashboardChargeurView(ChargeurRequisMixin, TemplateView):
    template_name = 'dashboard/chargeur.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        entreprise = self.request.user.entreprise
        ctx['entreprise'] = entreprise
        ctx['expeditions'] = (
            Expedition.objects.filter(entreprise=entreprise)
            .annotate(nb_offres=Count('offres'))
            .order_by('-created_at')
        )
        ctx['offres_recues'] = (
            Offre.objects.filter(expedition__entreprise=entreprise)
            .select_related('expedition', 'transporteur', 'vehicule')
            .order_by('-created_at')
        )
        return ctx


class DashboardTransporteurView(TransporteurRequisMixin, TemplateView):
    template_name = 'dashboard/transporteur.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        entreprise = self.request.user.entreprise
        ctx['entreprise'] = entreprise
        ctx['vehicules'] = entreprise.vehicules.order_by('immatriculation')
        ctx['mes_offres'] = (
            Offre.objects.filter(transporteur=entreprise)
            .select_related('expedition', 'vehicule')
            .order_by('-created_at')
        )
        ctx['expeditions_ouvertes'] = (
            Expedition.objects.filter(statut='publiee')
            .order_by('date_souhaitee')
        )
        return ctx