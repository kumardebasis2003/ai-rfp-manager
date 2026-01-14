# vendor/serializers.py

from rest_framework import serializers
from .models import Vendor

class VendorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = ['id', 'name', 'email', 'contact_person', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_email(self, value):
        if Vendor.objects.filter(email=value).exists():
            raise serializers.ValidationError("A vendor with this email already exists.")
        return value