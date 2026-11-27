#views
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from ExpeditionsApp.models import Expedition
from .forms import EntrepriseForm, InscriptionForm, ProfileForm
from .models import Entreprise, Utilisateur


def home(request):
    return HttpResponse("Welcome to the Entreprises App!")


# Inscription
class RegisterView(CreateView):
    form_class = InscriptionForm
    template_name = 'entreprises/register.html'
    # Après l'inscription : création de l'entreprise
    success_url = reverse_lazy('entreprises:create')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('entreprises:liste')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)   # crée l'utilisateur (self.object)
        login(self.request, self.object)      # connexion automatique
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
        return redirect('entreprises:login')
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

    def get_initial(self):
        initial = super().get_initial()
        # Pré-remplit le type avec le rôle choisi à l'inscription
        if self.request.user.role in ('chargeur', 'transporteur'):
            initial['type_entreprise'] = self.request.user.role
        return initial

    def form_valid(self, form):
        form.instance.gerant = self.request.user
        return super().form_valid(form)


class EntrepriseUpdateView(GerantOuAdminMixin, UpdateView):
    model = Entreprise
    template_name = 'entreprises/form.html'
    form_class = EntrepriseForm
    success_url = reverse_lazy('entreprises:liste')


class EntrepriseDeleteView(GerantOuAdminMixin, DeleteView):
    model = Entreprise
    template_name = 'entreprises/confirm_delete.html'
    success_url = reverse_lazy('entreprises:liste')