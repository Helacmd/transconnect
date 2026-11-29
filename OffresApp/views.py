from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from EntreprisesApp.mixins import TransporteurRequisMixin
from VehiculesApp.models import Vehicule
from ExpeditionsApp.models import Expedition
from .models import Offre
from .forms import OffreForm

# les pages de lecture restent publiques
class OffreListView(ListView):
    model = Offre
    template_name = "offres/liste.html"
    context_object_name = "offres"

class OffreDetailView(DetailView):
    model = Offre
    template_name = "offres/detail.html"
    context_object_name = "offre"

# connecté ne veut pas dire autorisé : un transporteur ne touche qu'à ses offres
class OffresDeMonEntrepriseMixin:
    def get_queryset(self):
        return Offre.objects.filter(transporteur=self.request.user.entreprise)

class OffreCreateView(TransporteurRequisMixin, CreateView):
    model = Offre
    template_name = "offres/form.html"
    form_class = OffreForm
    success_url = reverse_lazy("offres:liste")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        entreprise = self.request.user.entreprise
        # le transporteur est déduit de request.user : il est fixé avant is_valid()
        form.instance.transporteur = entreprise
        form.fields['vehicule'].queryset = Vehicule.objects.filter(entreprise=entreprise)
        form.fields['expedition'].queryset = Expedition.objects.filter(statut='publiee')
        return form

class OffreUpdateView(TransporteurRequisMixin, OffresDeMonEntrepriseMixin, UpdateView):
    model = Offre
    template_name = "offres/form.html"
    form_class = OffreForm
    success_url = reverse_lazy("offres:liste")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['vehicule'].queryset = Vehicule.objects.filter(entreprise=self.request.user.entreprise)
        return form

class OffreDeleteView(TransporteurRequisMixin, OffresDeMonEntrepriseMixin, DeleteView):
    model = Offre
    template_name = "offres/confirm_delete.html"
    context_object_name = "offre"
    success_url = reverse_lazy("offres:liste")