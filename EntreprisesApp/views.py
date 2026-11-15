from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Entreprise
from .forms import EntrepriseForm

class EntrepriseListView(ListView):
    model = Entreprise
    template_name = "entreprises/liste.html"
    context_object_name = "entreprises"

class EntrepriseDetailView(DetailView):
    model = Entreprise
    template_name = "entreprises/detail.html"
    context_object_name = "entreprise"

class EntrepriseCreateView(CreateView):
    model = Entreprise
    template_name = "entreprises/form.html"
    form_class = EntrepriseForm
    success_url = reverse_lazy("entreprises:liste")

class EntrepriseUpdateView(UpdateView):
    model = Entreprise
    template_name = "entreprises/form.html"
    form_class = EntrepriseForm
    success_url = reverse_lazy("entreprises:liste")

class EntrepriseDeleteView(DeleteView):
    model = Entreprise
    template_name = "entreprises/confirm_delete.html"
    context_object_name = "entreprise"
    success_url = reverse_lazy("entreprises:liste")
