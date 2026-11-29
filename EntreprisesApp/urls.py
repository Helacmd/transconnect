from django.urls import path
from . import views
from .views import (
    EntrepriseListView,
    EntrepriseDetailView,
    EntrepriseCreateView,
    EntrepriseUpdateView,
    EntrepriseDeleteView,
    ProfileUpdateView,
    DashboardChargeurView,
    DashboardTransporteurView,
)

app_name = 'entreprises'

# login / logout / inscription sont dans config/urls.py (sous comptes/)
urlpatterns = [
    path('', views.liste_entreprises, name='liste'),
    path('listview/', EntrepriseListView.as_view(), name='liste_view'),

    path('<int:pk>/', views.detail_entreprise, name='detail'),
    path('<int:pk>/detailview/', EntrepriseDetailView.as_view(), name='detail_view'),

    path('ajouter/', EntrepriseCreateView.as_view(), name='ajouter'),
    path('profile/', ProfileUpdateView.as_view(), name='profil'),
    path('account/delete/', views.supprimer_compte, name='supprimer_compte'),
    path('<int:pk>/update/', EntrepriseUpdateView.as_view(), name='update'),
    path('<int:pk>/deleteview/', EntrepriseDeleteView.as_view(), name='delete'),

    # tableaux de bord selon le type d'entreprise
    path('dashboard/chargeur/', DashboardChargeurView.as_view(), name='dashboard_chargeur'),
    path('dashboard/transporteur/', DashboardTransporteurView.as_view(), name='dashboard_transporteur'),
]