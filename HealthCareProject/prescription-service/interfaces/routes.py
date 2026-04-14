from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import os
import sys

from infrastructure.db import get_db
from infrastructure.repositories import SqlAlchemyCartRepository
from application.services import CartApplicationService
from interfaces.schemas import AddItemReq, RemoveItemReq, CartResp, CheckoutResp

# Shared Domain exceptions mapping
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import DomainException
except ImportError:
    class DomainException(Exception): pass


router = APIRouter()

def get_cart_svc(db: Session = Depends(get_db)):
    repo = SqlAlchemyCartRepository(db)
    return CartApplicationService(repo)

@router.get("/{user_id}", response_model=CartResp)
def get_cart(user_id: str, svc: CartApplicationService = Depends(get_cart_svc)):
    cart = svc.get_or_create_cart(user_id)
    return cart

@router.post("/{user_id}/items", response_model=CartResp)
def add_item(user_id: str, req: AddItemReq, svc: CartApplicationService = Depends(get_cart_svc)):
    try:
        cart = svc.add_item_to_cart(
            user_id=user_id,
            product_id=req.product_id,
            name=req.name,
            quantity=req.quantity,
            unit_price=req.unit_price
        )
        return cart
    except DomainException as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{user_id}/items/{product_id}", response_model=CartResp)
def remove_item(user_id: str, product_id: str, svc: CartApplicationService = Depends(get_cart_svc)):
    cart = svc.remove_item(user_id, product_id)
    return cart

@router.post("/{user_id}/checkout", response_model=CheckoutResp)
def checkout_cart(user_id: str, svc: CartApplicationService = Depends(get_cart_svc)):
    try:
        svc.checkout(user_id)
        return {"success": True, "message": "Cart checked out successfully"}
    except DomainException as e:
        raise HTTPException(status_code=400, detail=str(e))
