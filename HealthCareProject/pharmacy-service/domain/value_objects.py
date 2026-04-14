"""
pharmacy-service/domain/value_objects.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import ValueObject, InvalidValueObjectException
except ImportError:
    class ValueObject: pass
    class InvalidValueObjectException(Exception): pass


class Money(ValueObject):
    def __init__(self, amount: float, currency: str = "VND"):
        if amount < 0:
            raise InvalidValueObjectException("Amount cannot be negative")
        self.amount = amount
        self.currency = currency

    def equals(self, other: "Money") -> bool:
        return self.amount == other.amount and self.currency == other.currency

    def __repr__(self):
        return f"Money({self.amount} {self.currency})"


class SKU(ValueObject):
    """Stock Keeping Unit"""
    def __init__(self, value: str):
        if not value or len(value) < 4:
            raise InvalidValueObjectException("Invalid SKU format")
        self.value = value

    def equals(self, other: "SKU") -> bool:
        return self.value == other.value

    def __repr__(self):
        return f"SKU({self.value})"
