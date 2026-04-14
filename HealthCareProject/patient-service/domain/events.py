"""
patient-service/domain/events.py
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
class PatientProfileCreated(DomainEvent):
    user_id: str = ""
    fullname: str = ""
    
    def __post_init__(self):
        self.event_type = "PatientProfileCreated"
        if not getattr(self, 'occurred_at', None):
            self.occurred_at = "now"


@dataclass
class InsuranceAdded(DomainEvent):
    card_number: str = ""
    provider: str = ""
    
    def __post_init__(self):
        self.event_type = "InsuranceAdded"
        if not getattr(self, 'occurred_at', None):
            self.occurred_at = "now"
