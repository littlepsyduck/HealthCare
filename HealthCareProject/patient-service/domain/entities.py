"""
patient-service/domain/entities.py
"""
import sys, os
from typing import List, Optional

from domain.value_objects import HealthInsuranceCard, Address
from domain.events import PatientProfileCreated, InsuranceAdded

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import Aggregate, Entity, DomainException
except ImportError:
    class Entity:
        def __init__(self, id=None):
            import uuid
            self.id = id or str(uuid.uuid4())
    class Aggregate(Entity):
        def __init__(self, id=None):
            super().__init__(id)
            self._events = []
        def add_event(self, e): self._events.append(e)
    class DomainException(Exception): pass


class PatientInfoList(Entity):
    """Stores multiple addresses or emergency contacts inside Patient"""
    def __init__(self, id=None, info_type: str = "address", value: str = "", is_primary: bool = False):
        super().__init__(id)
        self.info_type = info_type
        self.value = value
        self.is_primary = is_primary


class Patient(Aggregate):
    """
    Patient Aggregate Root - Patient Context
    Manages medical profile, insurance info, and total spent logic.
    Linked 1-1 with Identity User via user_id.
    """
    
    def __init__(self, id=None, user_id: str = "", fullname: str = "", 
                 date_of_birth: str = None, gender: str = "", 
                 total_spent: float = 0.0):
        super().__init__(id)
        self.user_id = user_id
        self.fullname = fullname
        self.date_of_birth = date_of_birth
        self.gender = gender
        self.total_spent = total_spent
        
        self.insurance_card: Optional[HealthInsuranceCard] = None
        self._info_list: List[PatientInfoList] = []

    @classmethod
    def create_from_registration(cls, user_id: str, fullname: str):
        """Factory: Invoked by Eventbus (UserRegistered event)"""
        patient = cls(user_id=user_id, fullname=fullname)
        patient.add_event(PatientProfileCreated(
            aggregate_id=patient.id,
            user_id=user_id,
            fullname=fullname
        ))
        return patient

    def add_insurance(self, card_number: str, provider: str, expire_date: str):
        insurance = HealthInsuranceCard(card_number, provider, expire_date)
        self.insurance_card = insurance
        self.add_event(InsuranceAdded(
            aggregate_id=self.id,
            card_number=card_number,
            provider=provider
        ))

    def add_address(self, street: str, city: str, zip_code: str, is_primary: bool = False):
        addr_str = f"{street}, {city}, {zip_code}"
        
        if is_primary:
            # Set other addresses to not primary
            for info in self._info_list:
                if info.info_type == "address":
                    info.is_primary = False
                    
        self._info_list.append(PatientInfoList(
            info_type="address",
            value=addr_str,
            is_primary=is_primary
        ))

    def get_primary_address(self) -> Optional[str]:
        for info in self._info_list:
            if info.info_type == "address" and info.is_primary:
                return info.value
        # Fallback to first address if no primary
        for info in self._info_list:
            if info.info_type == "address":
                return info.value
        return None

    def add_to_total_spent(self, amount: float):
        """Invoked by Eventbus (OrderFulfilled event)"""
        if amount > 0:
            self.total_spent += amount
