"""
prescription-service/application/services.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from domain.entities import Cart
from domain.repositories import ICartRepository

try:
    from shared_ddd.base import DomainEventPublisher, DomainException
except ImportError:
    class DomainEventPublisher:
        @classmethod
        def publish(cls, e): pass
    class DomainException(Exception): pass


class CartApplicationService:
    def __init__(self, cart_repo: ICartRepository):
        self.cart_repo = cart_repo

    def get_or_create_cart(self, user_id: str) -> Cart:
        cart = self.cart_repo.get_by_user_id(user_id)
        if not cart:
            cart = Cart(user_id=user_id)
            self.cart_repo.add(cart)
        return cart

    def add_item_to_cart(self, user_id: str, product_id: str, name: str, quantity: int, unit_price: float) -> Cart:
        cart = self.get_or_create_cart(user_id)
        cart.add_item(product_id, name, quantity, unit_price)
        
        self.cart_repo.update(cart)
        
        for event in cart.get_events():
            DomainEventPublisher.publish(event)
        cart.clear_events()
        return cart

    def remove_item(self, user_id: str, product_id: str) -> Cart:
        cart = self.get_or_create_cart(user_id)
        cart.remove_item(product_id)
        self.cart_repo.update(cart)
        return cart

    def checkout(self, user_id: str) -> bool:
        """
        Checkout logic follows CQRS - the Domain Event CartSubmitted 
        will be picked up by Dispensing Service to create the actual Order.
        """
        cart = self.cart_repo.get_by_user_id(user_id)
        if not cart:
            raise DomainException("Cart not found")
            
        cart.submit_checkout()
        
        # Publish event for dispensing-service
        for event in cart.get_events():
            DomainEventPublisher.publish(event)
            
        # Empty cart after checkout
        cart.clear()
        cart.clear_events()
        self.cart_repo.update(cart)
        
        return True
