from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView,DeleteView,DetailView,CreateView,UpdateView
from EntreprisesApp.mixins import ChargeurRequisMixin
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
def listExpeditions(request):
    #expeditions= Expedition.objects.all()
    expeditions=Expedition.objects.filter(statut='publiee')
    return render(request,'expedition/list.html',{'expeditions':expeditions})
def detail(request,expedition_id):
    expedition= get_object_or_404(Expedition, id=expedition_id)
    return render(request,'expedition/detail.html',{'expedition':expedition})

# les pages de lecture restent publiques
class ExpeditionListView(ListView):
    model=Expedition
    template_name='expedition/list.html'#pardefaut cest list.html on force cette html
    context_object_name='expeditions'
class ExpeditionDetailView(DetailView):
    model=Expedition
    template_name='expedition/detail.html'#pardefaut cest list.html on force cette html
    context_object_name='expedition'

# connecté ne veut pas dire autorisé : un chargeur ne touche qu'à ses expéditions
class ExpeditionsDeMonEntrepriseMixin:
    def get_queryset(self):
        return Expedition.objects.filter(entreprise=self.request.user.entreprise)

class ExpeditionCreateView(ChargeurRequisMixin, CreateView):
    model=Expedition
    template_name='expedition/form.html'
    success_url=reverse_lazy('expedition:listcbv')
    form_class=ExpeditionForm

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise
        return super().form_valid(form)
class ExpeditionUpdateView(ChargeurRequisMixin, ExpeditionsDeMonEntrepriseMixin, UpdateView):
    model=Expedition
    template_name='expedition/form.html'
    success_url=reverse_lazy('expedition:listcbv')
    form_class=ExpeditionForm
class ExpeditionDeleteView(ChargeurRequisMixin, ExpeditionsDeMonEntrepriseMixin, DeleteView):
    model=Expedition
    template_name='expedition/confirm_delete.html'#pardefaut cest list.html on force cette html
    context_object_name='expedition'
    success_url=reverse_lazy('expedition:listcbv')