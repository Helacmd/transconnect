from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Offre
from .forms import OffreForm

class OffreListView(LoginRequiredMixin, ListView):
    model = Offre
    template_name = "offres/liste.html"
    context_object_name = "offres"

class OffreDetailView(LoginRequiredMixin, DetailView):
    model = Offre
    template_name = "offres/detail.html"
    context_object_name = "offre"

class OffreCreateView(LoginRequiredMixin, CreateView):
    model = Offre
    template_name = "offres/form.html"
    form_class = OffreForm
    success_url = reverse_lazy("offres:liste")

class OffreUpdateView(LoginRequiredMixin, UpdateView):
    model = Offre
    template_name = "offres/form.html"
    form_class = OffreForm
    success_url = reverse_lazy("offres:liste")

class OffreDeleteView(LoginRequiredMixin, DeleteView):
    model = Offre
    template_name = "offres/confirm_delete.html"
    context_object_name = "offre"
    success_url = reverse_lazy("offres:liste")