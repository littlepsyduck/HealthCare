"""
shared_ddd/base.py - DDD Building Blocks
Base classes for Domain-Driven Design implementation across all services.
Follows Eric Evans' tactical patterns: Entity, Value Object, Aggregate, Domain Event, Repository.
"""

from typing import Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from abc import ABC, abstractmethod
import uuid


# ============================================================================
# VALUE OBJECTS
# ============================================================================

class ValueObject(ABC):
    """
    Base class for Value Objects (DDD Tactical Pattern).
    Properties:
      - No identity: defined entirely by their attributes
      - Immutable: cannot be changed after creation
      - Equality: compared by attribute values, not by reference
    Example: Money(50000, "VND"), BloodType("O+"), Email("a@b.com")
    """

    @abstractmethod
    def equals(self, other: "ValueObject") -> bool:
        """Compare by attribute values"""
        pass

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        return self.equals(other)

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(tuple(sorted(self.__dict__.items())))


# ============================================================================
# ENTITIES
# ============================================================================

class Entity:
    """
    Base class for Entities (DDD Tactical Pattern).
    Properties:
      - Has unique identity that persists through state changes
      - Mutable: attributes can change, identity remains
      - Equality: compared by identity (ID), not by attributes
    Example: Patient(id=UUID) — same patient even if address changes
    """

    def __init__(self, id: Any = None):
        self.id = id or str(uuid.uuid4())

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        return self.id == other.id

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(self.id)


# ============================================================================
# AGGREGATES
# ============================================================================

class Aggregate(Entity):
    """
    Base class for Aggregate Roots (DDD Tactical Pattern).
    Properties:
      - Is an Entity that serves as the root of an Aggregate cluster
      - Controls access to all entities and VOs within the aggregate boundary
      - Maintains transactional consistency within the aggregate
      - Can raise Domain Events to communicate changes to other aggregates
    Invariant: External objects can only hold references to the Aggregate Root
    """

    def __init__(self, id: Any = None):
        super().__init__(id)
        self._events: List["DomainEvent"] = []

    def add_event(self, event: "DomainEvent") -> None:
        """Register a domain event to be published after persistence"""
        self._events.append(event)

    def get_events(self) -> List["DomainEvent"]:
        """Retrieve all pending domain events"""
        return self._events.copy()

    def clear_events(self) -> None:
        """Clear pending events (call after successful publish)"""
        self._events.clear()


# ============================================================================
# DOMAIN EVENTS
# ============================================================================

@dataclass
class DomainEvent:
    """
    Base class for Domain Events (DDD Tactical Pattern).
    Properties:
      - Record something significant that happened in the domain
      - Immutable: historical facts cannot be changed
      - Named in past tense: UserRegistered, OrderFulfilled
      - Carry the aggregate_id of the source aggregate
    Used for: inter-service communication via Event Bus (RabbitMQ)
    """
    aggregate_id: Any
    event_type: str
    occurred_at: Optional[datetime] = None

    def __post_init__(self):
        if self.occurred_at is None:
            self.occurred_at = datetime.utcnow()


class DomainEventPublisher:
    """
    In-memory event publisher for intra-process event handling.
    For inter-service events, use RabbitMQ EventBus (event_bus.py).
    """
    _handlers = {}

    @classmethod
    def subscribe(cls, event_type: str, handler):
        if event_type not in cls._handlers:
            cls._handlers[event_type] = []
        cls._handlers[event_type].append(handler)

    @classmethod
    def publish(cls, event: DomainEvent) -> None:
        event_type = event.__class__.__name__
        if event_type in cls._handlers:
            for handler in cls._handlers[event_type]:
                handler(event)

    @classmethod
    def clear(cls):
        cls._handlers.clear()


# ============================================================================
# REPOSITORIES (Interface / Port)
# ============================================================================

class IRepository(ABC):
    """
    Repository Interface (DDD Tactical Pattern).
    Defines the contract for aggregate persistence.
    Implementation lives in Infrastructure Layer — Domain Layer only
    depends on this interface (Dependency Inversion Principle).
    """

    @abstractmethod
    def add(self, aggregate: Aggregate) -> None:
        """Persist a new aggregate"""
        pass

    @abstractmethod
    def update(self, aggregate: Aggregate) -> None:
        """Update an existing aggregate"""
        pass

    @abstractmethod
    def remove(self, aggregate: Aggregate) -> None:
        """Remove an aggregate"""
        pass

    @abstractmethod
    def get_by_id(self, id: Any) -> Optional[Aggregate]:
        """Retrieve aggregate by identity"""
        pass


# ============================================================================
# DOMAIN SERVICES
# ============================================================================

class DomainService(ABC):
    """
    Base class for Domain Services (DDD Tactical Pattern).
    Contains business logic that doesn't naturally belong to any Entity or VO.
    Properties:
      - Stateless
      - Operates on multiple aggregates or external concepts
    Example: DrugInteractionService, InsuranceDiscountService
    """

    @abstractmethod
    def execute(self, *args, **kwargs):
        pass


# ============================================================================
# DOMAIN EXCEPTIONS
# ============================================================================

class DomainException(Exception):
    """Base exception for domain-level errors"""
    pass


class AggregateNotFoundException(DomainException):
    def __init__(self, aggregate_type: str, id: Any):
        super().__init__(f"{aggregate_type} with ID {id} not found")
        self.aggregate_type = aggregate_type
        self.aggregate_id = id


class InvalidValueObjectException(DomainException):
    """Raised when a Value Object receives invalid data"""
    pass


class InvalidAggregateStateException(DomainException):
    """Raised when an operation violates aggregate invariants"""
    pass


class AuthorizationException(DomainException):
    """Raised when a user lacks permission for an operation"""
    pass
