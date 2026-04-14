from pydantic import BaseModel
from typing import List

class AddItemReq(BaseModel):
    product_id: str
    name: str
    quantity: int
    unit_price: float

class RemoveItemReq(BaseModel):
    product_id: str

class CartItemResp(BaseModel):
    product_id: str
    name: str
    quantity: int
    unit_price: float
    cost: float

class CartResp(BaseModel):
    id: str
    user_id: str
    total_cost: float
    items: List[CartItemResp]

class CheckoutResp(BaseModel):
    success: bool
    message: str
