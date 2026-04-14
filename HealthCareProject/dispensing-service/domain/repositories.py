"""
dispensing-service/domain/repositories.py
"""
from abc import abstractmethod
from typing import Optional, List
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import IRepository
except ImportError:
    class IRepository: pass

from domain.entities import Order

class IOrderRepository(IRepository):
    @abstractmethod
    def get_by_user_id(self, user_id: str) -> List[Order]:
        """Fetch all orders for a specific user"""
        pass
        
    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        """Fetch orders for admin view"""
        pass
