from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from infrastructure.repositories import DjangoPatientRepository
from application.services import PatientApplicationService, DomainException
from interfaces.serializers import (
    InitProfileSerializer, InsuranceAddSerializer, 
    AddressAddSerializer, PatientResponseSerializer
)


def get_service():
    repo = DjangoPatientRepository()
    return PatientApplicationService(patient_repo=repo)


class PatientProfileAPIView(APIView):
    def get(self, request, user_id):
        repo = DjangoPatientRepository()
        patient = repo.get_by_user_id(user_id)
        if not patient:
            return Response({"detail": "Patient not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = PatientResponseSerializer(patient)
        return Response(serializer.data)

    def post(self, request):
        serializer = InitProfileSerializer(data=request.data)
        if serializer.is_valid():
            svc = get_service()
            try:
                patient = svc.get_or_create_patient(
                    user_id=serializer.validated_data['user_id'],
                    fullname=serializer.validated_data['fullname']
                )
                res = PatientResponseSerializer(patient)
                return Response(res.data, status=status.HTTP_201_CREATED)
            except DomainException as e:
                return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PatientInsuranceAPIView(APIView):
    def post(self, request, user_id):
        serializer = InsuranceAddSerializer(data=request.data)
        if serializer.is_valid():
            svc = get_service()
            try:
                patient = svc.add_insurance(
                    user_id=user_id,
                    card_number=serializer.validated_data['card_number'],
                    provider=serializer.validated_data['provider'],
                    expire_date=serializer.validated_data['expire_date']
                )
                res = PatientResponseSerializer(patient)
                return Response(res.data)
            except DomainException as e:
                return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PatientAddressAPIView(APIView):
    def post(self, request, user_id):
        serializer = AddressAddSerializer(data=request.data)
        if serializer.is_valid():
            svc = get_service()
            try:
                patient = svc.add_address(
                    user_id=user_id,
                    street=serializer.validated_data['street'],
                    city=serializer.validated_data['city'],
                    zip_code=serializer.validated_data['zip_code'],
                    is_primary=serializer.validated_data['is_primary']
                )
                res = PatientResponseSerializer(patient)
                return Response(res.data)
            except DomainException as e:
                return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
