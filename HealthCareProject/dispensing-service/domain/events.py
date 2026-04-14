"""
dispensing-service/domain/events.py - Domain Events
Domain events represent undeniable historical facts (state transitions).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import DomainEvent
except ImportError:
    from dataclasses import dataclass
    @dataclass
    class DomainEvent:
        aggregate_id: str
        event_type: str = ""

from dataclasses import dataclass
from typing import List


@dataclass
class OrderCreated(DomainEvent):
    user_id: str = ""
    total_amount: float = 0.0
    items: list = None
    
    def __post_init__(self):
        self.event_type = "OrderCreated"
        super().__post_init__()


@dataclass
class OrderConfirmed(DomainEvent):
    """Triggered after successful payment, signals pharmacy-svc to reserve stock"""
    order_id: str = ""
    user_id: str = ""
    total_amount: float = 0.0
    items: list = None
    
    def __post_init__(self):
        self.event_type = "OrderConfirmed"
        super().__post_init__()


@dataclass
class OrderFulfilled(DomainEvent):
    """Triggered when drugs are delivered. Signals Patient svc (total spent) & AI svc (interactions)"""
    order_id: str = ""
    user_id: str = ""
    total_amount: float = 0.0
    
    def __post_init__(self):
        self.event_type = "OrderFulfilled"
        super().__post_init__()


@dataclass
class OrderCancelled(DomainEvent):
    """Triggered if payment fails or out of stock"""
    order_id: str = ""
    reason: str = ""
    
    def __post_init__(self):
        self.event_type = "OrderCancelled"
        super().__post_init__()
