from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Offre
from .forms import OffreForm

class OffreListView(ListView):
    model = Offre
    template_name = "offres/liste.html"
    context_object_name = "offres"

class OffreDetailView(DetailView):
    model = Offre
    template_name = "offres/detail.html"
    context_object_name = "offre"

class OffreCreateView(CreateView):
    model = Offre
    template_name = "offres/form.html"
    form_class = OffreForm
    success_url = reverse_lazy("offres:liste")

class OffreUpdateView(UpdateView):
    model = Offre
    template_name = "offres/form.html"
    form_class = OffreForm
    success_url = reverse_lazy("offres:liste")

class OffreDeleteView(DeleteView):
    model = Offre
    template_name = "offres/confirm_delete.html"
    context_object_name = "offre"
    success_url = reverse_lazy("offres:liste")
