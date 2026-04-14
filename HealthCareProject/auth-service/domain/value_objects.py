"""
auth-service/domain/value_objects.py - Value Objects for Identity Context
Immutable, equality by attributes, no identity.
"""
import re
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from shared_ddd.base import ValueObject, InvalidValueObjectException


class Email(ValueObject):
    """Email address — validated, immutable"""

    def __init__(self, address: str):
        if not address or not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', address):
            raise InvalidValueObjectException(f"Invalid email: {address}")
        self._address = address.lower().strip()

    @property
    def address(self) -> str:
        return self._address

    def equals(self, other: "Email") -> bool:
        return self._address == other._address

    def __repr__(self):
        return f"Email({self._address})"

    def __hash__(self):
        return hash(self._address)


class CredentialHash(ValueObject):
    """Hashed password — never stores plain text"""

    def __init__(self, hash_value: str):
        if not hash_value or len(hash_value) < 10:
            raise InvalidValueObjectException("Invalid credential hash")
        self._hash = hash_value

    @property
    def value(self) -> str:
        return self._hash

    def equals(self, other: "CredentialHash") -> bool:
        return self._hash == other._hash

    def __repr__(self):
        return "CredentialHash(***)"


class UserId(ValueObject):
    """Strongly-typed user identity"""

    def __init__(self, value: str):
        if not value:
            raise InvalidValueObjectException("UserId cannot be empty")
        self._value = str(value)

    @property
    def value(self) -> str:
        return self._value

    def equals(self, other: "UserId") -> bool:
        return self._value == other._value

    def __repr__(self):
        return f"UserId({self._value})"

    def __hash__(self):
        return hash(self._value)
