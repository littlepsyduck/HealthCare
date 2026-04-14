"""
pharmacy-service/domain/entities.py
"""
import sys, os
from datetime import datetime, date

from domain.value_objects import Money, SKU
from domain.events import ProductCreated, InventoryUpdated, BatchReceived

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


class Category(Entity):
    def __init__(self, id=None, name: str = "", slug: str = "", description: str = ""):
        super().__init__(id)
        self.name = name
        self.slug = slug
        self.description = description


class Batch(Entity):
    def __init__(self, id=None, product_id: str = "", batch_number: str = "", 
                 expiration_date: date = None, initial_quantity: int = 0, 
                 current_quantity: int = 0):
        super().__init__(id)
        self.product_id = product_id
        self.batch_number = batch_number
        self.expiration_date = expiration_date
        self.initial_quantity = initial_quantity
        self.current_quantity = current_quantity
        
    def is_expired(self) -> bool:
        if not self.expiration_date:
            return False
        return self.expiration_date < date.today()

    def deduct(self, amount: int) -> int:
        """Deduct amount from this batch. Returns remaining amount to deduct (if any)"""
        if self.is_expired():
            raise DomainException(f"Cannot deduct from expired batch {self.batch_number}")
            
        if self.current_quantity >= amount:
            self.current_quantity -= amount
            return 0
        else:
            deducted = self.current_quantity
            self.current_quantity = 0
            return amount - deducted


class Product(Aggregate):
    """
    Product Aggregate Root - Product Catalog Context
    Manages its inventory across multiple batches.
    """
    
    def __init__(self, id=None, name: str = "", default_sku: str = "", 
                 price: float = 0.0, category_id: str = "", 
                 is_prescription_required: bool = False,
                 total_quantity: int = 0):
        super().__init__(id)
        self.name = name
        self.sku = SKU(default_sku) if default_sku else None
        self.price = Money(price)
        self.category_id = category_id
        self.is_prescription_required = is_prescription_required
        
        # Managed internally by aggregate, representing sum of valid batches
        self._total_quantity = total_quantity
        self._batches = []  # List of Batch entities

    @property
    def total_quantity(self):
        return self._total_quantity

    def load_batches(self, batches: list):
        """Used by Repository to hydrate aggregate"""
        self._batches = batches

    @classmethod
    def create(cls, name: str, sku: str, price: float, category_id: str, 
               is_prescription_required: bool = False):
        """Factory method"""
        product = cls(
            name=name, 
            default_sku=sku, 
            price=price, 
            category_id=category_id,
            is_prescription_required=is_prescription_required
        )
        product.add_event(ProductCreated(
            aggregate_id=product.id,
            name=name,
            sku=sku,
            price=price,
            category_id=category_id
        ))
        return product

    def block_inventory(self, quantity: int) -> bool:
        """Called during checkout to reserve inventory (OrderConfirmed)"""
        if quantity <= 0:
            raise DomainException("Quantity to block must be positive")
            
        if self._total_quantity < quantity:
            raise DomainException(f"Insufficient stock for {self.name}. Requested: {quantity}, Available: {self._total_quantity}")
            
        # Deduct across batches (FIFO logic based on expiration date usually, simplified here)
        # Note: In a real system we'd lock specific batches, here we just check total
        remaining_to_deduct = quantity
        
        # Sort batches by expiration date to use oldest first
        valid_batches = [b for b in self._batches if not b.is_expired() and b.current_quantity > 0]
        valid_batches.sort(key=lambda x: x.expiration_date or date.max)
        
        for batch in valid_batches:
            if remaining_to_deduct <= 0:
                break
            remaining_to_deduct = batch.deduct(remaining_to_deduct)
            
        self._total_quantity -= quantity
        
        self.add_event(InventoryUpdated(
            aggregate_id=self.id,
            product_id=self.id,
            new_quantity=self._total_quantity,
            reason="Blocked for order"
        ))
        return True

    def receive_batch(self, batch_number: str, expiration_date: date, quantity: int):
        """Receive new stock"""
        if quantity <= 0:
            raise DomainException("Quantity must be positive")
            
        batch = Batch(
            product_id=self.id,
            batch_number=batch_number,
            expiration_date=expiration_date,
            initial_quantity=quantity,
            current_quantity=quantity
        )
        self._batches.append(batch)
        self._total_quantity += quantity
        
        self.add_event(BatchReceived(
            aggregate_id=self.id,
            product_id=self.id,
            batch_number=batch_number,
            quantity=quantity,
            expiration_date=str(expiration_date)
        ))
        
        self.add_event(InventoryUpdated(
            aggregate_id=self.id,
            product_id=self.id,
            new_quantity=self._total_quantity,
            reason="Batch received"
        ))
        return batch
