# TransConnect Project
## Différence entre authentification et autorisation
- Authentification : répondre à la question « qui es-tu ? »;Django la gère avec
  `LoginView`, la session et `request.user`. `LoginRequiredMixin` vérifie seulement
  que l'utilisateur est connecté.
- **Autorisation** : répondre à la question « as-tu le droit de faire cette action
  sur cet objet ? ». Elle se vérifie dans la vue : `UserPassesTestMixin` pour le
  type d'entreprise (transporteur ou chargeur) et `get_queryset()` filtré sur
  l'entreprise connectée pour l'appartenance de l'objet.

## Ce que j'ai constaté (section VII)
Avec seulement `LoginRequiredMixin`, un transporteur A connecté pouvait ouvrir `/vehicules/<pk> modifier/` et `/vehicules/<pk>/supprimer/` d'un véhicule du transporteur B, sans aucune erreur, parce que `UpdateView` et `DeleteView` chargeaient l'objet avec `Vehicule.objects.all()`

Après correction (`VehiculesDeMonEntrepriseMixin` : `get_queryset()` filtré sur `request.user entreprise`), le même pk renvoie une **404** pour A et continue de fonctionner pour B. On renvoie 404 et non 403 pour ne pas confirmer à A que ce véhicule existe.

Le même principe est appliqué aux expéditions (un chargeur ne touche qu'aux siennes) et aux offres 
L'appartenance (entreprise, transporteur) est toujours décidée côté serveur à partir de `request user`, jamais depuis un champ de formulaire ou un pk dans l'URL
## Mot de passe oublié (réinitialisation par e-mail)
Le lien « Mot de passe oublié ? » de la page de connexion utilise les 4 vues fournies par
`django.contrib.auth.urls` : `password_reset` (saisie de l'e-mail), `password_reset_done`,
`password_reset_confirm` (nouveau mot de passe, lien reçu par e-mail) et `password_reset_complete`.
Les 4 pages et l'e-mail sont dans `templates/registration/` (l'e-mail est en français, le sujet est
dans `password_reset_subject.txt`).

- Le lien contient un jeton signé : il n'est utilisable qu'une seule fois et expire après 3 jours.
- Si l'adresse saisie n'existe pas, la même page de confirmation s'affiche et aucun e-mail n'est envoyé,
  pour ne pas révéler quels comptes existent.
- Envoi : SMTP Gmail si `EMAIL_HOST_USER` et `EMAIL_HOST_PASSWORD` (mot de passe d'application Google)
  sont présents dans le fichier `.env` ; sinon l'e-mail s'affiche dans le terminal (backend console).
  Le fichier `.env` n'est jamais versionné.

## Workshop S?curit? ? Partie A

Le sc?nario initial du sujet d?crit trois failles : cr?ation anonyme d'une
exp?dition, suppression anonyme d'une exp?dition et choix de son entreprise
dans la requ?te de cr?ation. La matrice v?rifie les protections de l'API actuelle.
Le router expose les noms au singulier, dont `/api/expedition/`.

| Compte | Requ?te | Attendu | Observ? |
| --- | --- | --- | --- |
| Anonyme | GET collection | 401 | 401 |
| Jeton DRF invalide | GET collection | 401 | 401 |
| chargeur_a | GET collection | 200 | 200 |
| transporteur_a | POST | 403 | 403 |
| chargeur_a | POST avec l'entreprise B dans le corps | 201, entreprise A | 201, entreprise A |
| chargeur_a | PATCH d'une exp?dition B | 403 | 403 |
| chargeur_a | PATCH de sa propre exp?dition | 200 | 200 |
| chargeur_a | DELETE de sa propre exp?dition | 204 | 204 |
| admin_a | DELETE d'une exp?dition B | 204 | 204 |
| transporteur_a | DELETE d'une exp?dition | 403 | 403 |

1. L'appel anonyme re?oit 401 car il doit s'authentifier. Le transporteur
   s'est identifi?, puis la permission de cr?ation lui refuse l'acc?s avec 403.
2. Avec l'authentification de session en premier, l'appel anonyme re?oit 403,
   car cette classe ne fournit pas d'en-t?te `WWW-Authenticate`.
3. Le statut d'une exp?dition devrait ?tre modifi? via des actions m?tier qui
   v?rifient le r?le, l'?tat de d?part et la transition demand?e.

## S?curit?

| Ressource | Lecture | Cr?ation | Modification et suppression |
| --- | --- | --- | --- |
| Exp?dition | Tout utilisateur authentifi? | Chargeur, pour son entreprise | Chargeur propri?taire ou administrateur |
| V?hicule | Tout utilisateur authentifi? | Transporteur, pour son entreprise | Transporteur propri?taire ou administrateur |
| Offre | Transporteur pour ses offres, chargeur pour les offres re?ues, administrateur pour toutes | Transporteur, pour son entreprise et avec un v?hicule de celle-ci | Transporteur propri?taire ou administrateur |
| Entreprise | Tout utilisateur authentifi? | Indisponible | Indisponibles |

Le chargeur propri?taire et l'administrateur peuvent consulter
`/api/expedition/{id}/offres/`. Les transporteurs ne voient que leurs offres,
car les prix et d?lais des concurrents sont des informations commerciales.

| Crit?re | Token DRF | JWT (SimpleJWT) |
| --- | --- | --- |
| V?rification | Recherche du jeton en base | Signature et expiration v?rifi?es localement, puis chargement de l'utilisateur |
| Dur?e de vie | Sans expiration automatique | Acc?s de 15 minutes, renouvellement pendant 1 jour |
| R?vocation | Supprimer le jeton en base | Attendre l'expiration de l'acc?s. Le blocage des refresh tokens n?cessite une liste noire. |
| Cas d'usage | Int?gration simple avec jeton persistant | Applications mobiles et clients qui renouvellent leur acc?s |

Les routes d'?mission sont `/api/auth/token/` et `/api/auth/jwt/`.
Le renouvellement utilise `/api/auth/jwt/refresh/`. Le jeton DRF s'envoie
avec le pr?fixe `Token`, et le JWT avec `Bearer`. Le contenu d'un JWT sign?
reste lisible. N'y placez aucune information secr?te.

La suite `python manage.py test` utilise une base temporaire pour v?rifier la
matrice, l'?mission et le renouvellement des JWT, le rejet d'un acc?s expir?,
les jetons DRF, l'attribution des propri?taires et la visibilit? des offres.
