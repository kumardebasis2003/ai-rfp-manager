# core/views.py

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import RFP
from .serializers import RFPSerializer, CreateRFPSerializer
from .services import parse_rfp_description


@extend_schema(
    summary="Create a new RFP from natural language",
    description=(
        "Submit a procurement need in plain English (e.g., 'I need 20 laptops...'). "
        "The system uses AI to extract structured data like items, budget, delivery window, etc."
    ),
    request=CreateRFPSerializer,
    responses={
        201: RFPSerializer,
        400: OpenApiResponse(description="Invalid input (e.g., missing or too short description)"),
    },
    tags=["RFPs"]
)
@api_view(['POST'])
def create_rfp(request):
    serializer = CreateRFPSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    raw_desc = serializer.validated_data['description']
    
    # Generate a short title
    title = " ".join(raw_desc.split()[:6])
    if len(title) < len(raw_desc):
        title += "..."

    # Parse with AI
    structured_data = parse_rfp_description(raw_desc)

    # Save to DB
    rfp = RFP.objects.create(
        title=title,
        raw_description=raw_desc,
        structured_data=structured_data,
        status="draft"
    )

    output_serializer = RFPSerializer(rfp)
    return Response(output_serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Get an RFP by ID",
    description="Retrieve a single RFP including its AI-parsed structured data.",
    responses={
        200: RFPSerializer,
        404: OpenApiResponse(description="RFP not found"),
    },
    tags=["RFPs"]
)
@api_view(['GET'])
def get_rfp(request, rfp_id):
    rfp = get_object_or_404(RFP, id=rfp_id)
    serializer = RFPSerializer(rfp)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    summary="List all RFPs",
    description="Returns a list of all RFPs, ordered by creation date (newest first).",
    responses={200: RFPSerializer(many=True)},
    tags=["RFPs"]
)
@api_view(['GET'])
def list_rfps(request):
    rfps = RFP.objects.all().order_by('-created_at')
    serializer = RFPSerializer(rfps, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)