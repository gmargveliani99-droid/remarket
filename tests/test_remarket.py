from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from marketplace.models import ActivityLog, Category, Listing
from users.models import Profile

User = get_user_model()


@pytest.mark.django_db
def test_user_registration_with_email_creates_profile(client):
    url = reverse("users:register")
    response = client.post(
        url,
        {
            "email": "newbuyer@remarket.local",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        },
    )
    assert response.status_code == 302
    user = User.objects.get(email="newbuyer@remarket.local")
    assert Profile.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_login_and_protected_dashboard_access(client):
    user = User.objects.create_user(
        email="member@remarket.local",
        password="StrongPass123!",
    )
    dashboard_url = reverse("marketplace:dashboard")

    anon_resp = client.get(dashboard_url)
    assert anon_resp.status_code == 302
    assert reverse("users:login") in anon_resp["Location"]

    logged_in = client.login(email="member@remarket.local", password="StrongPass123!")
    assert logged_in is True

    auth_resp = client.get(dashboard_url)
    assert auth_resp.status_code == 200


@pytest.mark.django_db
def test_listing_creation_triggers_activity_log_signal(client):
    seller = User.objects.create_user(
        email="seller@remarket.local",
        password="StrongPass123!",
    )
    category = Category.objects.create(name="Electronics")
    client.login(email="seller@remarket.local", password="StrongPass123!")

    create_url = reverse("marketplace:listing_create")
    response = client.post(
        create_url,
        {
            "title": "Wireless Mouse",
            "category": category.id,
            "description": "Ergonomic wireless mouse in great condition.",
            "price": Decimal("25.00"),
            "discount_price": Decimal("18.00"),
        },
    )
    assert response.status_code == 302

    listing = Listing.objects.get(title="Wireless Mouse", seller=seller)
    assert listing.is_discounted is True
    assert ActivityLog.objects.filter(listing=listing).exists()