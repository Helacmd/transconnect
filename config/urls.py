from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from EntreprisesApp.views import InscriptionView, apres_connexion

urlpatterns = [

    path(
        '',
        RedirectView.as_view(
            pattern_name='expedition:listcbv',
            permanent=False
        ),
        name='home'
    ),

    path('admin/', admin.site.urls),

    # authentification : login, logout, password_change... (django.contrib.auth.urls)
    path('comptes/inscription/', InscriptionView.as_view(), name='inscription'),
    path('comptes/apres-connexion/', apres_connexion, name='apres_connexion'),
    path('comptes/', include('django.contrib.auth.urls')),

    path(
        'entreprises/',
        include('EntreprisesApp.urls')
    ),

    path(
        'expeditions/',
        include('ExpeditionsApp.urls')
    ),

    path(
        'offres/',
        include('OffresApp.urls')
    ),

    path(
        'vehicules/',
        include('VehiculesApp.urls')
    ),
]