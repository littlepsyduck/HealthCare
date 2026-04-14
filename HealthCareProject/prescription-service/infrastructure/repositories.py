"""
prescription-service/infrastructure/repositories.py
"""
from typing import Optional
from sqlalchemy.orm import Session

from domain.entities import Cart, CartItem
from domain.repositories import ICartRepository
from infrastructure.db import CartModel, CartItemModel

class SqlAlchemyCartRepository(ICartRepository):
    def __init__(self, session: Session):
        self.session = session

    def _to_entity(self, model: CartModel) -> Cart:
        if not model:
            return None
        cart = Cart(id=model.id, user_id=model.user_id)
        for item_model in model.items:
            cart.items.append(CartItem(
                id=item_model.id,
                product_id=item_model.product_id,
                name=item_model.name,
                quantity=item_model.quantity,
                unit_price=float(item_model.unit_price)
            ))
        return cart

    def add(self, aggregate: Cart) -> None:
        model = CartModel(id=aggregate.id, user_id=aggregate.user_id)
        for item in aggregate.items:
            model.items.append(CartItemModel(
                product_id=item.product_id,
                name=item.name,
                quantity=item.quantity,
                unit_price=item.unit_price
            ))
        self.session.add(model)
        self.session.commit()

    def update(self, aggregate: Cart) -> None:
        model = self.session.query(CartModel).filter_by(id=aggregate.id).first()
        if model:
            # Simplistic update: clear and re-add items
            self.session.query(CartItemModel).filter_by(cart_id=model.id).delete()
            for item in aggregate.items:
                self.session.add(CartItemModel(
                    cart_id=model.id,
                    product_id=item.product_id,
                    name=item.name,
                    quantity=item.quantity,
                    unit_price=item.unit_price
                ))
            self.session.commit()

    def remove(self, aggregate: Cart) -> None:
        model = self.session.query(CartModel).filter_by(id=aggregate.id).first()
        if model:
            self.session.delete(model)
            self.session.commit()

    def get_by_id(self, id: str) -> Optional[Cart]:
        model = self.session.query(CartModel).filter_by(id=id).first()
        return self._to_entity(model)

    def get_by_user_id(self, user_id: str) -> Optional[Cart]:
        model = self.session.query(CartModel).filter_by(user_id=user_id).first()
        return self._to_entity(model)
