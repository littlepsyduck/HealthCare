"""
patient-service/application/services.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from domain.entities import Patient
from domain.repositories import IPatientRepository

try:
    from shared_ddd.base import DomainEventPublisher, DomainException
except ImportError:
    class DomainEventPublisher:
        @classmethod
        def publish(cls, e): pass
    class DomainException(Exception): pass


class PatientApplicationService:
    def __init__(self, patient_repo: IPatientRepository):
        self.patient_repo = patient_repo

    def get_or_create_patient(self, user_id: str, fullname: str) -> Patient:
        patient = self.patient_repo.get_by_user_id(user_id)
        if not patient:
            patient = Patient.create_from_registration(user_id, fullname)
            self.patient_repo.add(patient)
            
            for event in patient.get_events():
                DomainEventPublisher.publish(event)
            patient.clear_events()
            
        return patient

    def add_insurance(self, user_id: str, card_number: str, provider: str, expire_date: str) -> Patient:
        patient = self.patient_repo.get_by_user_id(user_id)
        if not patient:
            raise DomainException(f"Patient profile not found for user {user_id}")
            
        patient.add_insurance(card_number, provider, expire_date)
        
        self.patient_repo.update(patient)
        
        for event in patient.get_events():
            DomainEventPublisher.publish(event)
        patient.clear_events()
        
        return patient

    def add_address(self, user_id: str, street: str, city: str, zip_code: str, is_primary: bool) -> Patient:
        patient = self.patient_repo.get_by_user_id(user_id)
        if not patient:
            raise DomainException(f"Patient profile not found for user {user_id}")
            
        patient.add_address(street, city, zip_code, is_primary)
        
        self.patient_repo.update(patient)
        
        for event in patient.get_events():
            DomainEventPublisher.publish(event)
        patient.clear_events()
        
        return patient
