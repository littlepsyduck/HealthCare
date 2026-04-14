"""
prescription-service/domain/events.py - Domain Events representing cart boundaries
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

@dataclass
class CartItemAdded(DomainEvent):
    user_id: str = ""
    product_id: str = ""
    quantity: int = 0
    price: float = 0.0
    
    def __post_init__(self):
        self.event_type = "CartItemAdded"
        super().__post_init__()


@dataclass
class CartSubmitted(DomainEvent):
    """Event triggered when Cart is checked out, signaling dispensing-service to create Order"""
    user_id: str = ""
    total_amount: float = 0.0
    items: list = None
    
    def __post_init__(self):
        self.event_type = "CartSubmitted"
        self.items = self.items or []
        super().__post_init__()
