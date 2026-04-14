"""
auth-service/domain/events.py - Domain Events for Identity Context
"""
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from shared_ddd.base import DomainEvent


@dataclass
class UserRegistered(DomainEvent):
    """Raised when a new user account is created"""
    username: str = ""
    email: str = ""
    fullname: str = ""
    role: str = "customer"

    def __post_init__(self):
        self.event_type = "UserRegistered"
        super().__post_init__()


@dataclass
class UserLoggedIn(DomainEvent):
    """Raised when a user successfully authenticates"""
    username: str = ""

    def __post_init__(self):
        self.event_type = "UserLoggedIn"
        super().__post_init__()


@dataclass
class TokenIssued(DomainEvent):
    """Raised when JWT token pair is generated"""
    token_type: str = "access"

    def __post_init__(self):
        self.event_type = "TokenIssued"
        super().__post_init__()


@dataclass
class RoleAssigned(DomainEvent):
    """Raised when a role is assigned to a user"""
    role_name: str = ""
    assigned_by: str = ""

    def __post_init__(self):
        self.event_type = "RoleAssigned"
        super().__post_init__()


@dataclass
class AccountLocked(DomainEvent):
    """Raised when account is locked due to failed login attempts"""
    reason: str = ""

    def __post_init__(self):
        self.event_type = "AccountLocked"
        super().__post_init__()
