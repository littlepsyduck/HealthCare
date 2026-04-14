"""
medical-review-service/domain/entities.py - Review Aggregate
"""
import sys, os

from domain.events import ReviewSubmitted

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import Aggregate, DomainException
except ImportError:
    class Aggregate:
        def __init__(self, id=None):
            import uuid
            self.id = id or str(uuid.uuid4())
            self._events = []
        def add_event(self, e): self._events.append(e)
    class DomainException(Exception): pass


class Review(Aggregate):
    """
    Review Aggregate Root.
    Guarantees ratings are between 1 and 5.
    """
    def __init__(self, id=None, product_id: str = "", user_id: str = "", 
                 rating: int = 5, comment: str = ""):
        super().__init__(id)
        self.product_id = product_id
        self.user_id = user_id
        self.rating = rating
        self.comment = comment

    @classmethod
    def submit_review(cls, product_id: str, user_id: str, rating: int, comment: str):
        if not (1 <= rating <= 5):
            raise DomainException("Rating must be between 1 and 5")
            
        review = cls(
            product_id=product_id,
            user_id=user_id,
            rating=rating,
            comment=comment
        )
        
        review.add_event(ReviewSubmitted(
            aggregate_id=review.id,
            product_id=product_id,
            user_id=user_id,
            rating=rating
        ))
        
        return review
