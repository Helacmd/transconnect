from rest_framework.permissions import BasePermission


class IsChargeur(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return user.is_authenticated and user.role == 'chargeur' and hasattr(user, 'entreprise')


class IsTransporteur(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return user.is_authenticated and user.role == 'transporteur' and hasattr(user, 'entreprise')


class IsOwnerEntrepriseOrAdmin(BasePermission):
    """Object-level: admin, or the object's owner entreprise is the user's entreprise.
    The view can define `owner_field` (default: 'entreprise')."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_authenticated:
            return False
        if user.role == 'administrateur':
            return True
        if user.role != view.owner_role:
            return False
        entreprise = getattr(user, 'entreprise', None)
        owner_field = getattr(view, 'owner_field', 'entreprise')
        return entreprise is not None and getattr(obj, owner_field) == entreprise