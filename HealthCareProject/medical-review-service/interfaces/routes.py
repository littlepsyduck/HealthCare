from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.orm import Session
import os
import sys

from infrastructure.db import get_db
from infrastructure.repositories import SqlAlchemyReviewRepository
from application.services import ReviewApplicationService
from interfaces.schemas import ReviewSubmitReq, ReviewResp

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import DomainException
except ImportError:
    class DomainException(Exception): pass


router = APIRouter()

def get_review_svc(db: Session = Depends(get_db)):
    repo = SqlAlchemyReviewRepository(db)
    return ReviewApplicationService(repo)


@router.get("/{product_id}", response_model=List[ReviewResp])
def get_reviews(product_id: str, svc: ReviewApplicationService = Depends(get_review_svc)):
    reviews = svc.get_product_reviews(product_id)
    return reviews


@router.post("/{product_id}", response_model=ReviewResp, status_code=status.HTTP_201_CREATED)
def add_review(product_id: str, req: ReviewSubmitReq, svc: ReviewApplicationService = Depends(get_review_svc)):
    try:
        review = svc.add_review(
            product_id=product_id,
            user_id=req.user_id,
            rating=req.rating,
            comment=req.comment
        )
        return review
    except DomainException as e:
        raise HTTPException(status_code=400, detail=str(e))
