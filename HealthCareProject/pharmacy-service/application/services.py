"""
pharmacy-service/application/services.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from datetime import datetime
from domain.entities import Product
from domain.repositories import IProductRepository

try:
    from shared_ddd.base import DomainEventPublisher, DomainException
except ImportError:
    class DomainEventPublisher:
        @classmethod
        def publish(cls, e): pass
    class DomainException(Exception): pass


class PharmacyApplicationService:
    def __init__(self, product_repo: IProductRepository):
        self.product_repo = product_repo

    def create_product(self, name: str, sku: str, price: float, category_id: str, is_rx: bool) -> Product:
        if self.product_repo.get_by_sku(sku):
            raise DomainException(f"Product with SKU '{sku}' already exists")
            
        product = Product.create(
            name=name,
            sku=sku,
            price=price,
            category_id=category_id,
            is_prescription_required=is_rx
        )
        
        self.product_repo.add(product)
        
        for event in product.get_events():
            DomainEventPublisher.publish(event)
        product.clear_events()
        
        return product

    def block_inventory(self, product_id: str, quantity: int) -> bool:
        product = self.product_repo.get_by_id(product_id)
        if not product:
            raise DomainException(f"Product {product_id} not found")
            
        product.block_inventory(quantity)
        
        self.product_repo.update(product)
        
        for event in product.get_events():
            DomainEventPublisher.publish(event)
        product.clear_events()
        
        return True

    def receive_stock(self, product_id: str, batch_number: str, expiration_date_str: str, quantity: int) -> Product:
        product = self.product_repo.get_by_id(product_id)
        if not product:
            raise DomainException(f"Product {product_id} not found")
            
        # Parse date
        try:
            exp_date = datetime.strptime(expiration_date_str, "%Y-%m-%d").date()
        except ValueError:
            raise DomainException("Invalid expiration date format. Use YYYY-MM-DD")
            
        product.receive_batch(batch_number, exp_date, quantity)
        
        self.product_repo.update(product)
        
        for event in product.get_events():
            DomainEventPublisher.publish(event)
        product.clear_events()
        
        return product
