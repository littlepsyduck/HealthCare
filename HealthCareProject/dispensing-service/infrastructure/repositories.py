"""
dispensing-service/infrastructure/repositories.py
"""
import sys, os
from typing import Optional, List

from domain.entities import Order, OrderItem
from domain.value_objects import OrderStatus
from domain.repositories import IOrderRepository
from order_app.models import OrderModel, OrderItemModel

class DjangoOrderRepository(IOrderRepository):
    
    def _to_entity(self, model: OrderModel) -> Order:
        if not model:
            return None
            
        order = Order(
            id=model.id,
            user_id=model.user_id,
            status=OrderStatus(model.status)
        )
        for item in model.items.all():
            order.items.append(OrderItem(
                id=item.id,
                product_id=item.product_id,
                name=item.name,
                quantity=item.quantity,
                unit_price=float(item.unit_price)
            ))
        return order

    def add(self, aggregate: Order) -> None:
        model = OrderModel(
            id=aggregate.id,
            user_id=aggregate.user_id,
            status=aggregate.status.value
        )
        model.save()
        
        for item in aggregate.items:
            OrderItemModel.objects.create(
                id=item.id,
                order=model,
                product_id=item.product_id,
                name=item.name,
                quantity=item.quantity,
                unit_price=item.unit_price.amount
            )

    def update(self, aggregate: Order) -> None:
        OrderModel.objects.filter(id=aggregate.id).update(
            status=aggregate.status.value
        )
        # Note: OrderItems in this domain are immutable once created, 
        # so we don't need to update them if they don't change. 
        # If they could be modified, we would sync them here.

    def remove(self, aggregate: Order) -> None:
        OrderModel.objects.filter(id=aggregate.id).delete()

    def get_by_id(self, id: str) -> Optional[Order]:
        try:
            model = OrderModel.objects.prefetch_related('items').get(id=id)
            return self._to_entity(model)
        except OrderModel.DoesNotExist:
            return None

    def get_by_user_id(self, user_id: str) -> List[Order]:
        models = OrderModel.objects.prefetch_related('items').filter(user_id=user_id)
        return [self._to_entity(m) for m in models]

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        models = OrderModel.objects.prefetch_related('items').all()[skip:skip+limit]
        return [self._to_entity(m) for m in models]
