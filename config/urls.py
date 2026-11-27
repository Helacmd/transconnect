
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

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
