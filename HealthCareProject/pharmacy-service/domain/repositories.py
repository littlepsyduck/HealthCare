"""
pharmacy-service/domain/repositories.py
"""
from abc import abstractmethod
from typing import Optional, List
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import IRepository
except ImportError:
    class IRepository: pass

from domain.entities import Product, Category, Batch

class IProductRepository(IRepository):
    @abstractmethod
    def get_by_sku(self, sku: str) -> Optional[Product]:
        pass

    @abstractmethod
    def get_all(self, category_id: str = None, skip: int = 0, limit: int = 100) -> List[Product]:
        pass

class ICategoryRepository(IRepository):
    @abstractmethod
    def get_by_slug(self, slug: str) -> Optional[Category]:
        pass
    
    @abstractmethod
    def get_all(self) -> List[Category]:
        pass
