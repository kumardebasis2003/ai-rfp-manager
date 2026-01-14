# vendor/services.py

from .models import Vendor

def create_vendor(name: str, email: str, contact_person: str = "") -> Vendor:
    """
    Service to create a vendor (reusable, testable).
    Raises ValueError if email already exists.
    """
    if Vendor.objects.filter(email=email).exists():
        raise ValueError("A vendor with this email already exists.")
    return Vendor.objects.create(
        name=name,
        email=email,
        contact_person=contact_person
    )