"""
pharmacy-service/domain/events.py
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
        occurred_at: str = ""

from dataclasses import dataclass

@dataclass
class ProductCreated(DomainEvent):
    name: str = ""
    sku: str = ""
    price: float = 0.0
    category_id: str = ""
    
    def __post_init__(self):
        self.event_type = "ProductCreated"
        if not getattr(self, 'occurred_at', None):
            self.occurred_at = "now"


@dataclass
class InventoryUpdated(DomainEvent):
    product_id: str = ""
    new_quantity: int = 0
    reason: str = ""
    
    def __post_init__(self):
        self.event_type = "InventoryUpdated"
        if not getattr(self, 'occurred_at', None):
            self.occurred_at = "now"


@dataclass
class BatchReceived(DomainEvent):
    product_id: str = ""
    batch_number: str = ""
    quantity: int = 0
    expiration_date: str = ""
    
    def __post_init__(self):
        self.event_type = "BatchReceived"
        if not getattr(self, 'occurred_at', None):
            self.occurred_at = "now"
