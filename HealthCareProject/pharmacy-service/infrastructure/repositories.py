"""
pharmacy-service/infrastructure/repositories.py
"""
import sys, os
from typing import Optional, List
from datetime import date

from domain.entities import Product, Category, Batch
from domain.repositories import IProductRepository, ICategoryRepository
from product_service.models import ProductModel, CategoryModel, BatchModel

class DjangoProductRepository(IProductRepository):
    
    def _to_entity(self, model: ProductModel) -> Product:
        if not model:
            return None
        
        product = Product(
            id=model.id,
            name=model.name,
            default_sku=model.sku,
            price=float(model.price),
            category_id=model.category_id,
            is_prescription_required=model.is_prescription_required,
            total_quantity=model.total_quantity
        )
        
        # Hydrate batches
        batches = []
        for batch_model in model.batches.all():
            batches.append(Batch(
                id=batch_model.id,
                product_id=batch_model.product_id,
                batch_number=batch_model.batch_number,
                expiration_date=batch_model.expiration_date,
                initial_quantity=batch_model.initial_quantity,
                current_quantity=batch_model.current_quantity
            ))
        product.load_batches(batches)
        
        return product

    def add(self, aggregate: Product) -> None:
        model = ProductModel(
            id=aggregate.id,
            name=aggregate.name,
            sku=aggregate.sku.value,
            price=aggregate.price.amount,
            category_id=aggregate.category_id,
            is_prescription_required=aggregate.is_prescription_required,
            total_quantity=aggregate.total_quantity
        )
        model.save()
        
        # Save new batches if any
        for batch in aggregate._batches:
            if not BatchModel.objects.filter(id=batch.id).exists():
                b_model = BatchModel(
                    id=batch.id,
                    product=model,
                    batch_number=batch.batch_number,
                    expiration_date=batch.expiration_date,
                    initial_quantity=batch.initial_quantity,
                    current_quantity=batch.current_quantity
                )
                b_model.save()

    def update(self, aggregate: Product) -> None:
        ProductModel.objects.filter(id=aggregate.id).update(
            name=aggregate.name,
            sku=aggregate.sku.value,
            price=aggregate.price.amount,
            category_id=aggregate.category_id,
            is_prescription_required=aggregate.is_prescription_required,
            total_quantity=aggregate.total_quantity
        )
        
        # Sync batches
        for batch in aggregate._batches:
            BatchModel.objects.update_or_create(
                id=batch.id,
                defaults={
                    'current_quantity': batch.current_quantity,
                    'expiration_date': batch.expiration_date
                }
            )

    def remove(self, aggregate: Product) -> None:
        ProductModel.objects.filter(id=aggregate.id).delete()

    def get_by_id(self, id: str) -> Optional[Product]:
        try:
            model = ProductModel.objects.prefetch_related('batches').get(id=id)
            return self._to_entity(model)
        except ProductModel.DoesNotExist:
            return None

    def get_by_sku(self, sku: str) -> Optional[Product]:
        try:
            model = ProductModel.objects.prefetch_related('batches').get(sku=sku)
            return self._to_entity(model)
        except ProductModel.DoesNotExist:
            return None

    def get_all(self, category_id: str = None, skip: int = 0, limit: int = 100) -> List[Product]:
        query = ProductModel.objects.prefetch_related('batches').all()
        if category_id:
            query = query.filter(category_id=category_id)
        
        models = query[skip:skip+limit]
        return [self._to_entity(m) for m in models]
