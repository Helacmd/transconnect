from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Vehicule
from .forms import VehiculeForm

class VehiculeListView(LoginRequiredMixin, ListView):
    model = Vehicule
    template_name = "vehicules/liste.html"
    context_object_name = "vehicules"

class VehiculeDetailView(LoginRequiredMixin, DetailView):
    model = Vehicule
    template_name = "vehicules/detail.html"
    context_object_name = "vehicule"

class VehiculeCreateView(LoginRequiredMixin, CreateView):
    model = Vehicule
    template_name = "vehicules/form.html"
    form_class = VehiculeForm
    success_url = reverse_lazy("vehicules:liste")

class VehiculeUpdateView(LoginRequiredMixin, UpdateView):
    model = Vehicule
    template_name = "vehicules/form.html"
    form_class = VehiculeForm
    success_url = reverse_lazy("vehicules:liste")

class VehiculeDeleteView(LoginRequiredMixin, DeleteView):
    model = Vehicule
    template_name = "vehicules/confirm_delete.html"
    context_object_name = "vehicule"
    success_url = reverse_lazy("vehicules:liste")