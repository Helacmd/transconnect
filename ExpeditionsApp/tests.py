from datetime import timedelta
from secrets import token_urlsafe
from unittest.mock import patch

from django.utils import timezone
from rest_framework.authentication import SessionAuthentication
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from EntreprisesApp.models import Entreprise, Utilisateur
from ExpeditionsApp.api_views import ExpeditionViewSet


class WorkshopSecurityTests(APITestCase):
    expeditions = '/api/expedition/'
    vehicules = '/api/vehicule/'
    offres = '/api/offre/'

    @classmethod
    def setUpTestData(cls):
        cls.password = token_urlsafe(24)
        cls.users = {}
        cls.companies = {}
        roles = {
            'chargeur_a': 'chargeur',
            'chargeur_b': 'chargeur',
            'transporteur_a': 'transporteur',
            'transporteur_b': 'transporteur',
            'admin_a': 'administrateur',
        }
        for i, (name, role) in enumerate(roles.items(), 1):
            user = Utilisateur.objects.create_user(
                username=name, password=cls.password, email=f'{name}@example.com', role=role,
            )
            cls.users[name] = user
            if role != 'administrateur':
                cls.companies[name] = Entreprise.objects.create(
                    gerant=user, type_entreprise=role, raison_sociale=name,
                    matricule_fiscal=f'{i:07}/A/A/M/001', adresse='Adresse de test temporaire',
                )

    def authenticate(self, name):
        self.client.force_authenticate(self.users[name])

    def expedition_payload(self):
        return {
            'ville_depart': 'Sousse',
            'ville_arrivee': 'Tunis',
            'poids_kg': '100',
            'date_souhaitee': str(timezone.localdate() + timedelta(days=1)),
            'description': 'Test',
            'entreprise': self.companies['chargeur_b'].pk,
        }

    def create_expedition(self, name):
        self.authenticate(name)
        response = self.client.post(self.expeditions, self.expedition_payload(), format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['entreprise'], self.companies[name].pk)
        return f"{self.expeditions}{response.data['id']}/", response.data['id']

    def test_expedition_matrix(self):
        self.assertEqual(self.client.get(self.expeditions).status_code, 401)
        self.assertEqual(
            self.client.get(self.expeditions, HTTP_AUTHORIZATION='Token invalid').status_code, 401,
        )
        with patch.object(ExpeditionViewSet, 'authentication_classes', [SessionAuthentication]):
            self.assertEqual(self.client.get(self.expeditions).status_code, 403)
        self.authenticate('chargeur_a')
        self.assertEqual(self.client.get(self.expeditions).status_code, 200)
        self.authenticate('transporteur_a')
        response = self.client.post(self.expeditions, self.expedition_payload(), format='json')
        self.assertEqual(response.status_code, 403)
        own, _ = self.create_expedition('chargeur_a')
        other, _ = self.create_expedition('chargeur_b')
        self.authenticate('chargeur_a')
        self.assertEqual(self.client.patch(other, {'description': 'Test'}).status_code, 403)
        response = self.client.patch(
            own, {'description': 'OK', 'entreprise': self.companies['chargeur_b'].pk},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['entreprise'], self.companies['chargeur_a'].pk)
        self.authenticate('transporteur_a')
        self.assertEqual(self.client.delete(own).status_code, 403)
        self.authenticate('chargeur_a')
        self.assertEqual(self.client.delete(own).status_code, 204)
        self.authenticate('admin_a')
        self.assertEqual(self.client.delete(other).status_code, 204)

    def test_jwt_and_drf_token(self):
        credentials = {'username': 'chargeur_a', 'password': self.password}
        response = self.client.post('/api/auth/jwt/', credentials, format='json')
        self.assertEqual(response.status_code, 200)
        access = response.data['access']
        refresh = response.data['refresh']
        claims = AccessToken(access)
        self.assertEqual(claims['user_id'], self.users['chargeur_a'].pk)
        self.assertEqual(self.client.get(self.expeditions, HTTP_AUTHORIZATION=f'Bearer {access}').status_code, 200)
        claims.set_exp(lifetime=timedelta(seconds=-60))
        self.assertEqual(self.client.get(self.expeditions, HTTP_AUTHORIZATION=f'Bearer {claims}').status_code, 401)
        response = self.client.post('/api/auth/jwt/refresh/', {'refresh': refresh}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get(self.expeditions, HTTP_AUTHORIZATION=f"Bearer {response.data['access']}").status_code, 200)
        response = self.client.post('/api/auth/token/', credentials, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get(self.expeditions, HTTP_AUTHORIZATION=f"Token {response.data['token']}").status_code, 200)

    def test_vehicle_offer_and_company_permissions(self):
        expedition_url, expedition_id = self.create_expedition('chargeur_a')
        self.authenticate('transporteur_a')
        response = self.client.post(self.vehicules, {
            'immatriculation': 'TEST0001', 'type_vehicule': 'camionnette',
            'capacite_kg': 900, 'entreprise': self.companies['transporteur_b'].pk,
        }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        vehicle_id = response.data['id']
        self.assertEqual(response.data['entreprise'], self.companies['transporteur_a'].pk)
        self.assertEqual(self.client.get(expedition_url + 'offres/').status_code, 403)
        payload = {
            'prix': '30.00', 'delai_jours': 2, 'expedition': expedition_id,
            'vehicule': vehicle_id, 'transporteur': self.companies['transporteur_b'].pk,
        }
        self.authenticate('transporteur_b')
        self.assertEqual(
            self.client.patch(f'{self.vehicules}{vehicle_id}/', {'disponible': False}).status_code, 403,
        )
        self.assertEqual(self.client.post(self.offres, payload).status_code, 400)
        self.authenticate('transporteur_a')
        response = self.client.post(self.offres, payload)
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['transporteur'], self.companies['transporteur_a'].pk)
        offer_id = response.data['id']
        for name in ('transporteur_b', 'chargeur_b'):
            self.authenticate(name)
            self.assertEqual(self.client.get(f'{self.offres}{offer_id}/').status_code, 404)
        self.authenticate('chargeur_a')
        self.assertEqual(self.client.get(f'{self.offres}{offer_id}/').status_code, 200)
        self.assertEqual(self.client.patch(f'{self.offres}{offer_id}/', {'prix': '31.00'}).status_code, 403)
        self.assertEqual(self.client.get(expedition_url + 'offres/').status_code, 200)
        self.authenticate('admin_a')
        self.assertEqual(self.client.delete(f'{self.offres}{offer_id}/').status_code, 204)
        self.assertEqual(self.client.post('/api/entreprise/', {}).status_code, 405)
