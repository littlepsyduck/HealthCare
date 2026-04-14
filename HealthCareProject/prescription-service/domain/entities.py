"""
prescription-service/domain/entities.py - Cart Aggregate
"""
import sys, os
from typing import List

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import Aggregate, Entity, DomainException
except ImportError:
    class Entity:
        def __init__(self, id=None):
            import uuid
            self.id = id or str(uuid.uuid4())
    class Aggregate(Entity):
        def __init__(self, id=None):
            super().__init__(id)
            self._events = []
        def add_event(self, e): self._events.append(e)
    class DomainException(Exception): pass

from domain.events import CartItemAdded, CartSubmitted


class CartItem(Entity):
    def __init__(self, id=None, product_id: str = "", name: str = "", 
                 quantity: int = 1, unit_price: float = 0.0):
        super().__init__(id)
        self.product_id = product_id
        self.name = name
        self.quantity = quantity
        self.unit_price = unit_price
        
    @property
    def cost(self) -> float:
        return self.quantity * self.unit_price


class Cart(Aggregate):
    """
    Cart Aggregate Root - Prescription/Shopping Cart Context
    Manages collection of items and submission state.
    """
    
    def __init__(self, id=None, user_id: str = ""):
        super().__init__(id)
        self.user_id = user_id
        self.items: List[CartItem] = []
        
    @property
    def total_cost(self) -> float:
        return sum(item.cost for item in self.items)
        
    def add_item(self, product_id: str, name: str, quantity: int, unit_price: float):
        if quantity <= 0:
            raise DomainException("Quantity must be positive")
            
        # Check if already in cart, just increment
        existing = next((i for i in self.items if i.product_id == product_id), None)
        if existing:
            existing.quantity += quantity
        else:
            self.items.append(CartItem(
                product_id=product_id,
                name=name,
                quantity=quantity,
                unit_price=unit_price
            ))
            
        self.add_event(CartItemAdded(
            aggregate_id=self.id,
            user_id=self.user_id,
            product_id=product_id,
            quantity=quantity,
            price=unit_price
        ))
        
    def remove_item(self, product_id: str):
        self.items = [i for i in self.items if i.product_id != product_id]

    def clear(self):
        self.items.clear()

    def submit_checkout(self):
        """Submit the cart for Order creation"""
        if not self.items:
            raise DomainException("Cannot submit an empty cart")
            
        items_payload = [{
            "product_id": item.product_id,
            "name": item.name,
            "quantity": item.quantity,
            "unit_price": item.unit_price
        } for item in self.items]
        
        self.add_event(CartSubmitted(
            aggregate_id=self.id,
            user_id=self.user_id,
            total_amount=self.total_cost,
            items=items_payload
        ))
