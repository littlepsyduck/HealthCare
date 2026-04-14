"""
patient-service/domain/value_objects.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import ValueObject, InvalidValueObjectException
except ImportError:
    class ValueObject: pass
    class InvalidValueObjectException(Exception): pass


class HealthInsuranceCard(ValueObject):
    def __init__(self, card_number: str, provider: str, expire_date: str):
        if not card_number:
            raise InvalidValueObjectException("Card number is required")
        self.card_number = card_number
        self.provider = provider
        self.expire_date = expire_date
    
    def equals(self, other: "HealthInsuranceCard") -> bool:
        return self.card_number == other.card_number and self.provider == other.provider


class Address(ValueObject):
    def __init__(self, street: str, city: str, zip_code: str):
        self.street = street
        self.city = city
        self.zip_code = zip_code
        
    def equals(self, other: "Address") -> bool:
        return (self.street == other.street and 
                self.city == other.city and 
                self.zip_code == other.zip_code)
