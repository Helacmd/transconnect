from rest_framework.permissions import BasePermission


class IsChargeur(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'chargeur'


class IsTransporteur(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'transporteur'


class IsOwnerEntrepriseOrAdmin(BasePermission):
    """Object-level: admin, or the object's owner entreprise is the user's entreprise.
    The view can define `owner_field` (default: 'entreprise')."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role == 'admin':
            return True
        owner_field = getattr(view, 'owner_field', 'entreprise')
        return getattr(obj, owner_field) == user.entreprise