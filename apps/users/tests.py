import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from apps.users.serializers import UserSerializer
from apps.organisations.models import Organisation, OrganisationUser
from apps.labs.models import Lab, LabUser
from apps.iam.models import Role

User = get_user_model()

@pytest.mark.django_db
def test_create_user():
    """Test standard user creation and fields."""
    user = User.objects.create_user(
        email="testuser@example.com",
        password="testpassword123",
        first_name="Test",
        last_name="User"
    )
    assert user.email == "testuser@example.com"
    assert user.first_name == "Test"
    assert user.last_name == "User"
    assert user.is_active is True
    assert user.is_staff is False
    assert user.is_superuser is False
    assert user.check_password("testpassword123") is True
    assert str(user) == "Test User <testuser@example.com>"

@pytest.mark.django_db
def test_create_superuser():
    """Test superuser creation and permissions."""
    superuser = User.objects.create_superuser(
        email="admin@example.com",
        password="adminpassword123",
        first_name="Admin",
        last_name="User"
    )
    assert superuser.email == "admin@example.com"
    assert superuser.is_active is True
    assert superuser.is_staff is True
    assert superuser.is_superuser is True

@pytest.mark.django_db
def test_user_soft_delete():
    """Test user soft deletion and custom managers."""
    user = User.objects.create_user(
        email="softdelete@example.com",
        password="password123",
        first_name="Soft",
        last_name="Delete"
    )
    assert user.deleted_at is None
    assert user.is_deleted is False

    user.soft_delete()
    user.refresh_from_db()
    assert user.deleted_at is not None
    assert user.is_deleted is True

@pytest.mark.django_db
def test_user_serializer():
    """Test user serializer data validation and representation."""
    user_data = {
        "email": "serializer@example.com",
        "first_name": "Serial",
        "last_name": "Izer",
        "phone_number": "+1234567890",
    }
    serializer = UserSerializer(data=user_data)
    assert serializer.is_valid() is True
    
    # Check output representation
    user = User.objects.create_user(
        email="rep@example.com",
        password="password123",
        first_name="Rep",
        last_name="Res"
    )
    serializer = UserSerializer(instance=user)
    assert serializer.data["email"] == "rep@example.com"
    assert serializer.data["first_name"] == "Rep"
    assert serializer.data["last_name"] == "Res"
    assert serializer.data["account_type"] == "member"
    assert serializer.data["can_create_organisation"] is False


@pytest.mark.django_db
def test_user_serializer_marks_organisation_owner_account_type():
    user = User.objects.create_user(
        email="owner@example.com",
        password="password123",
        first_name="Owner",
        last_name="User",
    )
    Organisation.objects.create(
        name="Owner Org",
        slug="owner-org",
        created_by=user,
    )

    serializer = UserSerializer(instance=user)

    assert serializer.data["account_type"] == "organisation_owner"
    assert serializer.data["can_create_organisation"] is False


@pytest.mark.django_db
def test_user_serializer_returns_lab_roles():
    user = User.objects.create_user(
        email="lab.roles@example.com",
        password="password123",
        first_name="Lab",
        last_name="Member",
    )
    role = Role.objects.create(name="Lab Manager", is_system=True)
    organisation = Organisation.objects.create(
        name="Lab Roles Org",
        slug="lab-roles-org",
        created_by=user,
    )
    lab = Lab.objects.create(
        organisation=organisation,
        name="Physics Lab",
        created_by=user,
    )
    LabUser.objects.create(
        lab=lab,
        user=user,
        role=role,
        can_manage_inventory=True,
        created_by=user,
    )

    serializer = UserSerializer(instance=user)
    assert len(serializer.data["lab_roles"]) == 1
    assert serializer.data["lab_roles"][0] == {
        "lab_id": lab.id,
        "lab_name": "Physics Lab",
        "organisation_id": organisation.id,
        "organisation_name": "Lab Roles Org",
        "role_id": role.id,
        "role_name": "Lab Manager",
        "can_manage_inventory": True,
    }
    assert serializer.data["ui_context"]["primary_experience"] == "organisation_owner"
    assert serializer.data["ui_context"]["dashboard_variant"] == "owner_dashboard"
    assert serializer.data["ui_context"]["onboarding_state"]["organisation_created"] is True
    assert serializer.data["ui_context"]["onboarding_state"]["labs_count"] == 1
    assert serializer.data["ui_context"]["capabilities"]["can_manage_org_settings"] is True
    assert serializer.data["ui_context"]["capabilities"]["can_invite_members"] is True
    assert serializer.data["ui_context"]["capabilities"]["can_view_billing"] is True
    assert serializer.data["ui_context"]["capabilities"]["can_manage_inventory_any_lab"] is True
    assert serializer.data["ui_context"]["default_context"]["default_organisation_id"] == organisation.id
    assert serializer.data["ui_context"]["default_context"]["default_lab_id"] == lab.id
    assert "ORGANISATION_OWNER" in serializer.data["ui_context"]["badges"]
    assert "LAB_MANAGER" in serializer.data["ui_context"]["badges"]


@pytest.mark.django_db
def test_user_serializer_member_ui_context():
    user = User.objects.create_user(
        email="member.ui.context@example.com",
        password="password123",
        first_name="Member",
        last_name="Only",
    )

    serializer = UserSerializer(instance=user)
    ui_context = serializer.data["ui_context"]

    assert ui_context["primary_experience"] == "member"
    assert ui_context["dashboard_variant"] == "member_dashboard"
    assert ui_context["onboarding_state"]["joined_organisations_count"] == 0
    assert ui_context["onboarding_state"]["pending_invites_count"] == 0
    assert ui_context["capabilities"]["can_create_organisation"] is False
    assert ui_context["capabilities"]["can_manage_org_settings"] is False
    assert ui_context["capabilities"]["can_invite_members"] is False
    assert ui_context["capabilities"]["can_view_billing"] is False
    assert ui_context["capabilities"]["can_manage_inventory_any_lab"] is False
    assert ui_context["default_context"]["default_organisation_id"] is None
    assert ui_context["default_context"]["default_lab_id"] is None
    assert ui_context["navigation_sections"] == [
        "organisations",
        "overview",
        "my_labs",
        "bookings",
        "profile",
    ]
    assert ui_context["badges"] == []


@pytest.mark.django_db
def test_user_serializer_allows_org_creation_for_existing_org_admin():
    user = User.objects.create_user(
        email="org.admin@example.com",
        password="password123",
        first_name="Org",
        last_name="Admin",
    )
    organisation = Organisation.objects.create(
        name="Admin Org",
        slug="admin-org",
        created_by=user,
    )
    OrganisationUser.objects.create(
        organisation=organisation,
        user=user,
        is_admin=True,
        created_by=user,
    )

    serializer = UserSerializer(instance=user)
    assert serializer.data["can_create_organisation"] is True
    assert serializer.data["ui_context"]["capabilities"]["can_create_organisation"] is True


@pytest.mark.django_db
def test_user_serializer_invited_org_admin_gets_admin_ui_context():
    owner = User.objects.create_user(
        email="owner@example.com",
        password="password123",
        first_name="Owner",
        last_name="User",
    )
    invited_admin = User.objects.create_user(
        email="invited.admin@example.com",
        password="password123",
        first_name="Invited",
        last_name="Admin",
    )
    organisation = Organisation.objects.create(
        name="Shared Org",
        slug="shared-org",
        created_by=owner,
    )
    OrganisationUser.objects.create(
        organisation=organisation,
        user=invited_admin,
        is_admin=True,
        created_by=owner,
    )

    serializer = UserSerializer(instance=invited_admin)
    ui_context = serializer.data["ui_context"]

    assert serializer.data["account_type"] == "member"
    assert ui_context["navigation_sections"] == [
        "organisations",
        "overview",
        "labs",
        "members",
        "organisation_settings",
        "profile",
    ]
    assert ui_context["capabilities"]["can_manage_org_settings"] is True
    assert ui_context["capabilities"]["can_invite_members"] is True
    assert ui_context["capabilities"]["can_view_billing"] is False


@pytest.mark.django_db
def test_member_signup_success():
    client = APIClient()
    payload = {
        "email": "member.signup@example.com",
        "first_name": "Member",
        "last_name": "User",
        "phone_number": "+910000000001",
        "password": "MemberPass@123",
        "signup_type": "member",
    }

    response = client.post("/api/v1/users/register/", payload, format="json")

    assert response.status_code == 201
    user = User.objects.get(email="member.signup@example.com")
    assert user.first_name == "Member"
    assert Organisation.objects.filter(created_by=user).count() == 0


@pytest.mark.django_db
def test_organisation_signup_success_creates_org_and_admin_membership():
    client = APIClient()
    payload = {
        "email": "org.signup@example.com",
        "first_name": "Org",
        "last_name": "Owner",
        "password": "OrgPass@123",
        "signup_type": "organisation",
        "organisation_name": "Org Signup School",
        "organisation_slug": "org-signup-school",
        "organisation_description": "Created during signup",
        "organisation_phone": "+910000000002",
        "organisation_website": "https://org-signup.example.com",
        "organisation_address": {"city": "Pune", "country": "India"},
        "organisation_logo_url": "https://cdn.example.com/logo.png",
    }

    response = client.post("/api/v1/users/register/", payload, format="json")

    assert response.status_code == 201
    user = User.objects.get(email="org.signup@example.com")
    organisation = Organisation.objects.get(slug="org-signup-school")
    membership = OrganisationUser.objects.get(organisation=organisation, user=user)
    assert organisation.created_by == user
    assert membership.is_admin is True


@pytest.mark.django_db
def test_one_email_can_create_only_one_organisation():
    client = APIClient()
    signup_payload = {
        "email": "single.org.owner@example.com",
        "first_name": "Single",
        "last_name": "Owner",
        "password": "SingleOrgPass@123",
        "signup_type": "organisation",
        "organisation_name": "First Org",
        "organisation_slug": "first-org-owner",
    }
    signup_response = client.post("/api/v1/users/register/", signup_payload, format="json")
    assert signup_response.status_code == 201

    login_response = client.post(
        "/api/v1/users/auth/login/",
        {"email": "single.org.owner@example.com", "password": "SingleOrgPass@123"},
        format="json",
    )
    assert login_response.status_code == 200
    access_token = login_response.data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    second_org_payload = {
        "name": "Second Org",
        "slug": "second-org-owner",
        "description": "Should fail due to one-organisation ownership guard.",
        "phone": "+910000000003",
        "website": "https://second-org.example.com",
        "address": {"city": "Mumbai", "country": "India"},
        "logo_url": "https://cdn.example.com/second.png",
    }
    second_org_response = client.post("/api/v1/organisations/", second_org_payload, format="json")

    assert second_org_response.status_code == 400
    assert "already created an organisation" in str(second_org_response.data).lower()
    owner = User.objects.get(email="single.org.owner@example.com")
    assert Organisation.objects.filter(created_by=owner).count() == 1


@pytest.mark.django_db
def test_non_admin_member_cannot_create_organisation():
    user = User.objects.create_user(
        email="member.no.create@example.com",
        password="MemberPass@123",
        first_name="Member",
        last_name="NoCreate",
    )
    client = APIClient()
    client.force_authenticate(user=user)

    payload = {
        "name": "Blocked Org",
        "slug": "blocked-org",
        "description": "Should fail because requester is not org admin.",
        "address": {"city": "Pune", "country": "India"},
    }
    response = client.post("/api/v1/organisations/", payload, format="json")

    assert response.status_code == 403
    assert "only organisation admins can create organisations" in str(response.data).lower()
    assert Organisation.objects.filter(slug="blocked-org").exists() is False


@pytest.mark.django_db
def test_invite_requires_existing_registered_user():
    inviter = User.objects.create_user(
        email="inviter@example.com",
        password="InviterPass@123",
        first_name="Invite",
        last_name="Sender",
    )
    organisation = Organisation.objects.create(
        name="Invite Org",
        slug="invite-org",
        created_by=inviter,
    )
    OrganisationUser.objects.create(
        organisation=organisation,
        user=inviter,
        is_admin=True,
        created_by=inviter,
    )
    lab = Lab.objects.create(
        organisation=organisation,
        name="Invite Lab",
        created_by=inviter,
    )
    role = Role.objects.create(name="Student", is_system=True, created_by=inviter)

    client = APIClient()
    client.force_authenticate(user=inviter)
    payload = {
        "email": "unknown.member@example.com",
        "lab": lab.id,
        "role": role.id,
        "can_manage_inventory": False,
    }
    response = client.post(f"/api/v1/organisations/{organisation.id}/invites/", payload, format="json")

    assert response.status_code == 400
    assert "registered account" in str(response.data).lower()


@pytest.mark.django_db
def test_organisation_signup_requires_organisation_fields():
    client = APIClient()
    payload = {
        "email": "missing.org.fields@example.com",
        "first_name": "Missing",
        "last_name": "Fields",
        "password": "MissingFields@123",
        "signup_type": "organisation",
    }

    response = client.post("/api/v1/users/register/", payload, format="json")

    assert response.status_code == 400
    assert "organisation_name" in response.data["detail"]
    assert "organisation_slug" in response.data["detail"]
