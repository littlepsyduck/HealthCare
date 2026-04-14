"""
medical-review-service/domain/repositories.py
"""
from abc import abstractmethod
from typing import List
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import IRepository
except ImportError:
    class IRepository: pass

from domain.entities import Review

class IReviewRepository(IRepository):
    @abstractmethod
    def get_by_product_id(self, product_id: str) -> List[Review]:
        pass
    
    @abstractmethod
    def has_user_reviewed(self, product_id: str, user_id: str) -> bool:
        pass
