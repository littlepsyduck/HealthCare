"""
patient-service/domain/repositories.py
"""
from abc import abstractmethod
from typing import Optional
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import IRepository
except ImportError:
    class IRepository: pass

from domain.entities import Patient

class IPatientRepository(IRepository):
    @abstractmethod
    def get_by_user_id(self, user_id: str) -> Optional[Patient]:
        pass

    @abstractmethod
    def exists_for_user(self, user_id: str) -> bool:
        pass
