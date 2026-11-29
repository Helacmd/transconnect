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