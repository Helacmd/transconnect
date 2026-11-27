from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView,DeleteView,DetailView,CreateView,UpdateView
from .models import Expedition
from .forms import ExpeditionForm
from django.urls import reverse_lazy
#dima objet request fi kol fonctionview(cest quoi le demande de user et cest quoi
#achaque fois on declare reponse

# Create your views here.
#chaque click aal lien is a request automatiquement
def home(request):
    return HttpResponse("welcome to the Expedition App!")
def afficher(request,name):
    #return HttpResponse(f"hello ,{name}!")
    return render (request,'expedition/afficher.html',{'name':name})
@login_required
def listExpeditions(request):
    #expeditions= Expedition.objects.all()
    expeditions=Expedition.objects.filter(statut='publiee')
    return render(request,'expedition/list.html',{'expeditions':expeditions})
@login_required
def detail(request,expedition_id):
    expedition= get_object_or_404(Expedition, id=expedition_id)
    return render(request,'expedition/detail.html',{'expedition':expedition})
class ExpeditionListView(LoginRequiredMixin, ListView):
    model=Expedition
    template_name='expedition/list.html'#pardefaut cest list.html on force cette html
    context_object_name='expeditions'
class ExpeditionDetailView(LoginRequiredMixin, DetailView):
    model=Expedition
    template_name='expedition/detail.html'#pardefaut cest list.html on force cette html
    context_object_name='expedition'
class ExpeditionDeleteView(LoginRequiredMixin, DeleteView):
    model=Expedition
    template_name='expedition/confirm_delete.html'#pardefaut cest list.html on force cette html
    context_object_name='expedition'
    success_url=reverse_lazy('expedition:listcbv')
class ExpeditionCreateView(LoginRequiredMixin, CreateView):
    model=Expedition
    template_name='expedition/form.html'
    success_url=reverse_lazy('expedition:listcbv')
    form_class=ExpeditionForm
class ExpeditionUpdateView(LoginRequiredMixin, UpdateView):
    model=Expedition
    template_name='expedition/form.html'
    success_url=reverse_lazy('expedition:listcbv')
    form_class=ExpeditionForm