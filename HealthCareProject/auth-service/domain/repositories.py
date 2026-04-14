"""
auth-service/domain/repositories.py - Repository Interfaces
"""
from abc import abstractmethod
from typing import Optional, List
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import IRepository
except ImportError:
    class IRepository:
        pass

from domain.entities import User


class IUserRepository(IRepository):
    """
    Repository interface for User aggregate.
    Defines ONLY domain-specific queries. Basic add/update/remove 
    are inherited from IRepository.
    """

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[User]:
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        pass

    @abstractmethod
    def username_exists(self, username: str) -> bool:
        pass

    @abstractmethod
    def email_exists(self, email: str) -> bool:
        pass
