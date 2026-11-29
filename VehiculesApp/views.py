from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from EntreprisesApp.mixins import TransporteurRequisMixin
from .models import Vehicule
from .forms import VehiculeForm

# les pages de lecture restent publiques
class VehiculeListView(ListView):
    model = Vehicule
    template_name = "vehicules/liste.html"
    context_object_name = "vehicules"

class VehiculeDetailView(DetailView):
    model = Vehicule
    template_name = "vehicules/detail.html"
    context_object_name = "vehicule"

# connecté ne veut pas dire autorisé : on restreint aux véhicules de l'entreprise connectée
# (un pk d'une autre entreprise devient introuvable : 404)
class VehiculesDeMonEntrepriseMixin:
    def get_queryset(self):
        return Vehicule.objects.filter(entreprise=self.request.user.entreprise)

class VehiculeCreateView(TransporteurRequisMixin, CreateView):
    model = Vehicule
    template_name = "vehicules/form.html"
    form_class = VehiculeForm
    success_url = reverse_lazy("vehicules:liste")

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise
        return super().form_valid(form)

class VehiculeUpdateView(TransporteurRequisMixin,
                         VehiculesDeMonEntrepriseMixin,
                         UpdateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = "vehicules/form.html"
    success_url = reverse_lazy("vehicules:liste")

class VehiculeDeleteView(TransporteurRequisMixin,
                         VehiculesDeMonEntrepriseMixin,
                         DeleteView):
    model = Vehicule
    template_name = "vehicules/confirm_delete.html"
    context_object_name = "vehicule"
    success_url = reverse_lazy("vehicules:liste")