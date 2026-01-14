# vendor/views.py

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import (
    extend_schema,
    OpenApiResponse,
    OpenApiExample
)
from .models import Vendor
from .serializers import VendorSerializer


@extend_schema(
    summary="List all vendors",
    description="Retrieve a list of all registered vendors. Results are sorted alphabetically by name.",
    responses={
        200: VendorSerializer(many=True),
    },
    tags=["Vendors"],
    examples=[
        OpenApiExample(
            "Example Vendor List",
            value=[
                {
                    "id": 1,
                    "name": "TechSupply Inc",
                    "email": "quotes@techsupply.com",
                    "contact_person": "Jane Doe",
                    "created_at": "2026-01-15T10:30:00Z"
                }
            ],
            response_only=True,
        )
    ]
)
@api_view(['GET'])
def list_vendors(request):
    vendors = Vendor.objects.all().order_by('name')
    serializer = VendorSerializer(vendors, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    summary="Create a new vendor",
    description=(
        "Register a new vendor in the system. "
        "The vendor's email must be unique. "
        "Used when onboarding suppliers for RFP distribution."
    ),
    request=VendorSerializer,
    responses={
        201: OpenApiResponse(
            response=VendorSerializer,
            description="Vendor created successfully",
            examples=[
                OpenApiExample(
                    "Successful Creation",
                    value={
                        "id": 2,
                        "name": "Global Electronics Ltd",
                        "email": "procurement@globalelec.com",
                        "contact_person": "Mark Lee",
                        "created_at": "2026-01-15T11:00:00Z"
                    }
                )
            ]
        ),
        400: OpenApiResponse(
            description="Bad Request – Invalid input (e.g., missing name or invalid email)"
        ),
        409: OpenApiResponse(
            description="Conflict – A vendor with this email already exists"
        ),
    },
    tags=["Vendors"]
)
@api_view(['POST'])
def create_vendor(request):
    serializer = VendorSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Check for duplicate email (extra safety beyond DB constraint)
    if Vendor.objects.filter(email=serializer.validated_data['email']).exists():
        return Response(
            {"error": "A vendor with this email already exists."},
            status=status.HTTP_409_CONFLICT
        )

    vendor = serializer.save()
    return Response(VendorSerializer(vendor).data, status=status.HTTP_201_CREATED)