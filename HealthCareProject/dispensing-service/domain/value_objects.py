"""
dispensing-service/domain/value_objects.py - Value Objects
Following strict DDD and "Analysis to Design" Entity-Boundary-Control principles.
Value objects encapsulate logic and are immutable.
"""
from enum import Enum
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import ValueObject, InvalidValueObjectException
except ImportError:
    class ValueObject: pass
    class InvalidValueObjectException(Exception): pass


class OrderStatus(str, Enum):
    """Explicit state transitions for the Order lifecycle"""
    PENDING = "PENDING"
    PAYMENT_PROCESSING = "PAYMENT_PROCESSING"
    VALIDATED = "VALIDATED"
    FULFILLED = "FULFILLED"
    CANCELLED = "CANCELLED"


class Money(ValueObject):
    def __init__(self, amount: float, currency: str = "VND"):
        if amount < 0:
            raise InvalidValueObjectException("Money amount cannot be negative")
        self.amount = amount
        self.currency = currency

    def equals(self, other: "Money") -> bool:
        return self.amount == other.amount and self.currency == other.currency

    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise InvalidValueObjectException("Cannot add different currencies")
        return Money(self.amount + other.amount, self.currency)

    def __repr__(self):
        return f"{self.amount} {self.currency}"
