"""
dispensing-service/application/services.py - Application Services
The "Control Objects" representing Use Cases.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from domain.entities import Order
from domain.repositories import IOrderRepository

try:
    from shared_ddd.base import DomainEventPublisher, DomainException
except ImportError:
    class DomainEventPublisher:
        @classmethod
        def publish(cls, e): pass
    class DomainException(Exception): pass


class OrderApplicationService:
    def __init__(self, order_repo: IOrderRepository):
        self.order_repo = order_repo

    def handle_cart_submitted(self, user_id: str, items_data: list) -> Order:
        """Event Handler: Creates a new order when cart is submitted"""
        order = Order.create_from_cart(user_id=user_id, cart_items_data=items_data)
        self.order_repo.add(order)
        
        for event in order.get_events():
            DomainEventPublisher.publish(event)
        order.clear_events()
        
        return order

    def lock_order_for_payment(self, order_id: str) -> Order:
        """Use Case: User selects payment method and starts transaction"""
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise DomainException(f"Order {order_id} not found")
            
        order.lock_for_payment()
        self.order_repo.update(order)
        
        for event in order.get_events():
            DomainEventPublisher.publish(event)
        order.clear_events()
        
        return order

    def confirm_payment(self, order_id: str) -> Order:
        """Use Case: Payment gateway callback"""
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise DomainException(f"Order {order_id} not found")
            
        order.confirm_payment()
        self.order_repo.update(order)
        
        for event in order.get_events():
            DomainEventPublisher.publish(event)
        order.clear_events()
        
        return order

    def fulfill_order(self, order_id: str) -> Order:
        """Use Case: Admin confirms delivery"""
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise DomainException(f"Order {order_id} not found")
            
        order.fulfill()
        self.order_repo.update(order)
        
        for event in order.get_events():
            DomainEventPublisher.publish(event)
        order.clear_events()
        
        return order
