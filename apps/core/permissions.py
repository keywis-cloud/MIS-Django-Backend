"""
Base DRF permission classes.
  - IsAuthenticatedWithJWT: standard JWT auth check
  - HasLabPermission: checks a codename against the user's role in a lab
  - IsOrgAdmin: checks if the user is an admin of the organisation
  - IsMachineAuthenticated: legacy header auth via X-API-Key (unused by ESP32 consume/status)
  - IsLabAuthenticated: legacy lab header auth via X-Lab-Key (retired for hardware; machine IoT uses body/query key only)
"""
from rest_framework.permissions import BasePermission
from django.core.cache import cache


class IsAuthenticatedWithJWT(BasePermission):
    """Standard JWT-authenticated user check."""

    message = "Authentication required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)


class IsOrgAdmin(BasePermission):
    """
    Checks if the authenticated user is an admin of the target organisation.
    Expects `org_id` as a URL kwarg or query param.
    """

    message = "You must be an organisation admin to perform this action."

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        org_id = view.kwargs.get("org_id") or request.query_params.get("org_id")
        if not org_id:
            return False

        from apps.organisations.models import OrganisationUser
        return OrganisationUser.objects.filter(
            organisation_id=org_id,
            user=request.user,
            is_admin=True,
            deleted_at__isnull=True,
        ).exists()


INVENTORY_PERMISSION_CODENAMES = frozenset({"inventory:read", "inventory:write"})


class HasLabPermission(BasePermission):
    """
    Checks the user's role in a lab has the required permission codename.
    Inventory access for lab managers also requires can_manage_inventory on LabUser.
    Subclass and set `required_permission` or pass it via view attribute.
    Results are cached for 5 minutes.
    """

    message = "You do not have the required permission for this lab."
    required_permission = None

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False

        lab_id = view.kwargs.get("lab_id")
        codename = getattr(view, "required_permission", self.required_permission)
        if not lab_id or not codename:
            return False

        cache_key = f"perm:{request.user.pk}:{lab_id}:{codename}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        from apps.iam.models import RolePermission
        from apps.labs.models import Lab
        from apps.labs.services import user_can_manage_lab_inventory

        has_perm = RolePermission.objects.filter(
            role__lab_users__lab_id=lab_id,
            role__lab_users__user=request.user,
            role__lab_users__deleted_at__isnull=True,
            permission__codename=codename,
        ).exists()

        if not has_perm and codename in INVENTORY_PERMISSION_CODENAMES:
            lab = Lab.objects.filter(pk=lab_id).first()
            if lab and user_can_manage_lab_inventory(request.user, lab):
                has_perm = True

        cache.set(cache_key, has_perm, timeout=300)
        return has_perm


class HasLabInventoryRead(HasLabPermission):
    required_permission = "inventory:read"


class HasLabInventoryWrite(HasLabPermission):
    required_permission = "inventory:write"


class IsMachineAuthenticated(BasePermission):
    """
    IoT machine authentication via X-API-Key header.
    Looks up the machine by its api_key.
    """

    message = "Valid machine API key required."

    def has_permission(self, request, view):
        api_key = request.headers.get("X-API-Key") or request.META.get("HTTP_X_API_KEY")
        if not api_key:
            return False

        cache_key = f"machine_api_key:{api_key}"
        machine_id = cache.get(cache_key)

        if machine_id is None:
            from apps.machines.models import Machine
            try:
                machine = Machine.objects.get(api_key=api_key)
                cache.set(cache_key, machine.pk, timeout=3600)
                request.machine = machine
                return True
            except Machine.DoesNotExist:
                return False

        from apps.machines.models import Machine
        try:
            request.machine = Machine.objects.get(pk=machine_id)
            return True
        except Machine.DoesNotExist:
            return False


class IsLabAuthenticated(BasePermission):
    """
    IoT lab authentication via X-Lab-Key header.
    Used by RFID terminals to authenticate against a lab.
    """

    message = "Valid lab API key required."

    def has_permission(self, request, view):
        api_key = request.headers.get("X-Lab-Key") or request.META.get("HTTP_X_LAB_KEY")
        if not api_key:
            return False

        cache_key = f"lab_api_key:{api_key}"
        lab_id = cache.get(cache_key)

        if lab_id is None:
            from apps.labs.models import Lab
            try:
                lab = Lab.objects.get(api_key=api_key)
                cache.set(cache_key, lab.pk, timeout=3600)
                request.lab = lab
                return True
            except Lab.DoesNotExist:
                return False

        from apps.labs.models import Lab
        try:
            request.lab = Lab.objects.get(pk=lab_id)
            return True
        except Lab.DoesNotExist:
            return False
