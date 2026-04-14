"""
dispensing-service/domain/entities.py - Entities and Aggregates
Encapsulates all business rules regarding Order Lifecycle.
"""
import sys, os
from typing import List

from domain.value_objects import OrderStatus, Money
from domain.events import OrderCreated, OrderConfirmed, OrderFulfilled, OrderCancelled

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


class OrderItem(Entity):
    def __init__(self, id=None, product_id: str = "", name: str = "", 
                 quantity: int = 1, unit_price: float = 0.0):
        super().__init__(id)
        self.product_id = product_id
        self.name = name
        self.quantity = quantity
        self.unit_price = Money(unit_price)

    @property
    def cost(self) -> Money:
        return Money(self.quantity * self.unit_price.amount)


class Order(Aggregate):
    """
    Order Aggregate Root.
    Guards invariants: Cannot pay if not PENDING. Cannot fulfill if not VALIDATED.
    """
    def __init__(self, id=None, user_id: str = "", status: OrderStatus = OrderStatus.PENDING):
        super().__init__(id)
        self.user_id = user_id
        self.status = status
        self.items: List[OrderItem] = []
        
    @property
    def total_amount(self) -> Money:
        total = sum(item.cost.amount for item in self.items)
        return Money(total)

    @classmethod
    def create_from_cart(cls, user_id: str, cart_items_data: list):
        """Factory Method"""
        order = cls(user_id=user_id, status=OrderStatus.PENDING)
        for item_data in cart_items_data:
            order.items.append(OrderItem(
                product_id=item_data.get('product_id'),
                name=item_data.get('name'),
                quantity=item_data.get('quantity'),
                unit_price=item_data.get('unit_price')
            ))
            
        order.add_event(OrderCreated(
            aggregate_id=order.id,
            user_id=order.user_id,
            total_amount=order.total_amount.amount,
            items=cart_items_data
        ))
        return order

    def lock_for_payment(self):
        """State Transition: PENDING -> PAYMENT_PROCESSING"""
        if self.status != OrderStatus.PENDING:
            raise DomainException(f"Cannot process payment for order in {self.status.value} state.")
        self.status = OrderStatus.PAYMENT_PROCESSING

    def confirm_payment(self):
        """State Transition: PAYMENT_PROCESSING -> VALIDATED"""
        if self.status != OrderStatus.PAYMENT_PROCESSING:
            raise DomainException("Payment cannot be confirmed unless processing.")
            
        self.status = OrderStatus.VALIDATED
        
        # This event triggers the Saga to deduct stock in pharmacy-service
        items_payload = [{
            "product_id": item.product_id,
            "quantity": item.quantity
        } for item in self.items]
        
        self.add_event(OrderConfirmed(
            aggregate_id=self.id,
            order_id=self.id,
            user_id=self.user_id,
            total_amount=self.total_amount.amount,
            items=items_payload
        ))

    def fulfill(self):
        """State Transition: VALIDATED -> FULFILLED"""
        if self.status != OrderStatus.VALIDATED:
            raise DomainException(f"Order must be VALIDATED before fulfillment. Current: {self.status.value}")
            
        self.status = OrderStatus.FULFILLED
        
        self.add_event(OrderFulfilled(
            aggregate_id=self.id,
            order_id=self.id,
            user_id=self.user_id,
            total_amount=self.total_amount.amount
        ))

    def cancel(self, reason: str):
        """State Transition: Any -> CANCELLED"""
        if self.status == OrderStatus.FULFILLED:
            raise DomainException("Cannot cancel an already fulfilled order.")
            
        self.status = OrderStatus.CANCELLED
        
        self.add_event(OrderCancelled(
            aggregate_id=self.id,
            order_id=self.id,
            reason=reason
        ))
