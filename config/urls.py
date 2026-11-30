from django.contrib import admin
from django.urls import path, include
from EntreprisesApp.views import InscriptionView, accueil, apres_connexion
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from ExpeditionsApp.api_views import ExpeditionViewSet
from VehiculesApp.api_views import VehiculeViewSet
from OffresApp.api_views import OffreViewSet
from EntreprisesApp.api_views import EntrepriseViewSet
router=DefaultRouter()
router.register('expedition',ExpeditionViewSet)
router.register('vehicule',VehiculeViewSet)
router.register('offre',OffreViewSet)
router.register('entreprise',EntrepriseViewSet)
urlpatterns = [
    path('api/',include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
    path('api-auth/token/', obtain_auth_token),
    path('api/auth/token/', obtain_auth_token),
    path('api/auth/jwt/', TokenObtainPairView.as_view()),
    path('api/auth/jwt/refresh/', TokenRefreshView.as_view()),
    # page d'entrée : visiteur -> login ; utilisateur connecté -> son tableau de bord
    path('', accueil, name='home'),
    path('admin/', admin.site.urls),
    # authentification : login, logout, password_change... (django.contrib.auth.urls)
    path('comptes/inscription/', InscriptionView.as_view(), name='inscription'),
    path('comptes/apres-connexion/', apres_connexion, name='apres_connexion'),
    path('comptes/', include('django.contrib.auth.urls')),
    path('entreprises/',include('EntreprisesApp.urls')),
    path('expeditions/',include('ExpeditionsApp.urls')),
    path('offres/',include('OffresApp.urls')),
    path('vehicules/',include('VehiculesApp.urls')),
]