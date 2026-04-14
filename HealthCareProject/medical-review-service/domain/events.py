"""
medical-review-service/domain/events.py - Review domain events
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
class ReviewSubmitted(DomainEvent):
    product_id: str = ""
    user_id: str = ""
    rating: int = 0
    
    def __post_init__(self):
        self.event_type = "ReviewSubmitted"
        super().__post_init__()
