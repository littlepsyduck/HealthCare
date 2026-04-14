"""
medical-review-service/infrastructure/repositories.py
"""
from typing import List
from sqlalchemy.orm import Session

from domain.entities import Review
from domain.repositories import IReviewRepository
from infrastructure.db import ReviewModel

class SqlAlchemyReviewRepository(IReviewRepository):
    def __init__(self, session: Session):
        self.session = session

    def _to_entity(self, model: ReviewModel) -> Review:
        if not model:
            return None
        return Review(
            id=model.id,
            product_id=model.product_id,
            user_id=model.user_id,
            rating=model.rating,
            comment=model.comment
        )

    def add(self, aggregate: Review) -> None:
        model = ReviewModel(
            id=aggregate.id,
            product_id=aggregate.product_id,
            user_id=aggregate.user_id,
            rating=aggregate.rating,
            comment=aggregate.comment
        )
        self.session.add(model)
        self.session.commit()

    def update(self, aggregate: Review) -> None:
        model = self.session.query(ReviewModel).filter_by(id=aggregate.id).first()
        if model:
            model.rating = aggregate.rating
            model.comment = aggregate.comment
            self.session.commit()

    def remove(self, aggregate: Review) -> None:
        model = self.session.query(ReviewModel).filter_by(id=aggregate.id).first()
        if model:
            self.session.delete(model)
            self.session.commit()

    def get_by_id(self, id: str) -> Review:
        model = self.session.query(ReviewModel).filter_by(id=id).first()
        return self._to_entity(model)

    def get_by_product_id(self, product_id: str) -> List[Review]:
        models = self.session.query(ReviewModel).filter_by(product_id=product_id).all()
        return [self._to_entity(m) for m in models]

    def has_user_reviewed(self, product_id: str, user_id: str) -> bool:
        count = self.session.query(ReviewModel).filter_by(
            product_id=product_id, user_id=user_id
        ).count()
        return count > 0
