"""
medical-review-service/application/services.py - Application Services
The "Control Objects" representing Use Cases.
"""
import sys, os
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from domain.entities import Review
from domain.repositories import IReviewRepository

try:
    from shared_ddd.base import DomainEventPublisher, DomainException
except ImportError:
    class DomainEventPublisher:
        @classmethod
        def publish(cls, e): pass
    class DomainException(Exception): pass


class ReviewApplicationService:
    def __init__(self, review_repo: IReviewRepository):
        self.review_repo = review_repo

    def add_review(self, product_id: str, user_id: str, rating: int, comment: str) -> Review:
        """Use Case: Submit a product review"""
        if self.review_repo.has_user_reviewed(product_id, user_id):
            raise DomainException(f"User {user_id} has already reviewed product {product_id}")
            
        review = Review.submit_review(product_id, user_id, rating, comment)
        self.review_repo.add(review)
        
        for event in review.get_events():
            DomainEventPublisher.publish(event)
        review.clear_events()
        
        return review

    def get_product_reviews(self, product_id: str) -> List[Review]:
        return self.review_repo.get_by_product_id(product_id)
