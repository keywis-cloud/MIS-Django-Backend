import pytest
from django.contrib.auth import get_user_model
from apps.users.serializers import UserSerializer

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
