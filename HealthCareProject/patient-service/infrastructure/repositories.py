"""
patient-service/infrastructure/repositories.py
"""
import sys, os
from typing import Optional

from domain.entities import Patient, PatientInfoList
from domain.value_objects import HealthInsuranceCard
from domain.repositories import IPatientRepository
from patient_app.models import PatientModel, PatientInfoModel

class DjangoPatientRepository(IPatientRepository):
    
    def _to_entity(self, model: PatientModel) -> Patient:
        if not model:
            return None
        
        patient = Patient(
            id=model.id,
            user_id=model.user_id,
            fullname=model.fullname,
            date_of_birth=str(model.date_of_birth) if model.date_of_birth else None,
            gender=model.gender,
            total_spent=float(model.total_spent)
        )
        
        # Hydrate Insurance
        if model.insurance_card_number:
            patient.insurance_card = HealthInsuranceCard(
                model.insurance_card_number,
                model.insurance_provider,
                str(model.insurance_expire_date) if model.insurance_expire_date else ""
            )
            
        # Hydrate Address/Info
        for info in model.info_list.all():
            patient._info_list.append(PatientInfoList(
                info_type=info.info_type,
                value=info.value,
                is_primary=info.is_primary
            ))
            
        return patient

    def add(self, aggregate: Patient) -> None:
        model = PatientModel(
            id=aggregate.id,
            user_id=aggregate.user_id,
            fullname=aggregate.fullname,
            date_of_birth=aggregate.date_of_birth,
            gender=aggregate.gender,
            total_spent=aggregate.total_spent
        )
        if aggregate.insurance_card:
            model.insurance_card_number = aggregate.insurance_card.card_number
            model.insurance_provider = aggregate.insurance_card.provider
            model.insurance_expire_date = aggregate.insurance_card.expire_date
            
        model.save()
        
        for info in aggregate._info_list:
            PatientInfoModel.objects.create(
                patient=model,
                info_type=info.info_type,
                value=info.value,
                is_primary=info.is_primary
            )

    def update(self, aggregate: Patient) -> None:
        model = PatientModel.objects.get(id=aggregate.id)
        model.fullname = aggregate.fullname
        model.date_of_birth = aggregate.date_of_birth
        model.gender = aggregate.gender
        model.total_spent = aggregate.total_spent
        
        if aggregate.insurance_card:
            model.insurance_card_number = aggregate.insurance_card.card_number
            model.insurance_provider = aggregate.insurance_card.provider
            model.insurance_expire_date = aggregate.insurance_card.expire_date
        
        model.save()
        
        # Sync info_list (simplistic sync = clear and insert)
        model.info_list.all().delete()
        for info in aggregate._info_list:
            PatientInfoModel.objects.create(
                patient=model,
                info_type=info.info_type,
                value=info.value,
                is_primary=info.is_primary
            )

    def remove(self, aggregate: Patient) -> None:
        PatientModel.objects.filter(id=aggregate.id).delete()

    def get_by_id(self, id: str) -> Optional[Patient]:
        try:
            model = PatientModel.objects.prefetch_related('info_list').get(id=id)
            return self._to_entity(model)
        except PatientModel.DoesNotExist:
            return None

    def get_by_user_id(self, user_id: str) -> Optional[Patient]:
        try:
            model = PatientModel.objects.prefetch_related('info_list').get(user_id=user_id)
            return self._to_entity(model)
        except PatientModel.DoesNotExist:
            return None

    def exists_for_user(self, user_id: str) -> bool:
        return PatientModel.objects.filter(user_id=user_id).exists()
