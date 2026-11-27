from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from . import views
from .views import (
    EntrepriseListView,
    EntrepriseDetailView,
    EntrepriseCreateView,
    EntrepriseUpdateView,
    EntrepriseDeleteView,
    RegisterView,
    ProfileUpdateView,
)

app_name = 'entreprises'

urlpatterns = [
    path('', views.liste_entreprises, name='liste'),
    path('listview/', EntrepriseListView.as_view(), name='liste_view'),

    path('<int:pk>/', views.detail_entreprise, name='detail'),
    path('<int:pk>/detailview/', EntrepriseDetailView.as_view(), name='detail_view'),

    path('create/', EntrepriseCreateView.as_view(), name='create'),
    path('profile/', ProfileUpdateView.as_view(), name='profil'),
    path('account/delete/', views.supprimer_compte, name='supprimer_compte'),
    path('<int:pk>/update/', EntrepriseUpdateView.as_view(), name='update'),
    path('<int:pk>/deleteview/', EntrepriseDeleteView.as_view(), name='delete'),

    path('login/', auth_views.LoginView.as_view(template_name='entreprises/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),

    # Réinitialisation du mot de passe (templates : password_reset.html + password_reset_email.txt)
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='entreprises/password_reset.html',
        email_template_name='entreprises/password_reset_email.txt',
        success_url=reverse_lazy('entreprises:password_reset_done'),
        extra_context={'etape': 'demande'},
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='entreprises/password_reset.html',
        extra_context={'etape': 'done'},
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='entreprises/password_reset.html',
        success_url=reverse_lazy('entreprises:password_reset_complete'),
        extra_context={'etape': 'confirm'},
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='entreprises/password_reset.html',
        extra_context={'etape': 'complete'},
    ), name='password_reset_complete'),
]