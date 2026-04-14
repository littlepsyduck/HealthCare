"""
auth-service/infrastructure/repositories.py - SQLAlchemy implementation of IUserRepository
"""

from typing import Optional, List
from sqlalchemy.orm import Session

from domain.entities import User
from domain.repositories import IUserRepository
from infrastructure.db import UserModel

class SqlAlchemyUserRepository(IUserRepository):
    """
    Concrete implementation of IUserRepository using SQLAlchemy.
    Maps between Domain Entity (User) and ORM Model (UserModel).
    """

    def __init__(self, session: Session):
        self.session = session

    def _to_entity(self, model: UserModel) -> User:
        """Map ORM Model -> Domain Entity"""
        if not model:
            return None
            
        user = User(
            id=model.id,
            username=model.username,
            email=model.email,
            password_hash=model.password_hash,
            fullname=model.fullname,
            phone=model.phone,
            role=model.role,
            is_active=model.is_active,
            failed_login_count=model.failed_login_count
        )
        user.created_at = model.created_at
        user.last_login = model.last_login
        return user

    def _to_model(self, entity: User, model: UserModel = None) -> UserModel:
        """Map Domain Entity -> ORM Model"""
        if not model:
            model = UserModel(id=entity.id)
            
        model.username = entity.username
        model.email = entity.email
        model.password_hash = entity.password_hash
        model.fullname = entity.fullname
        model.phone = entity.phone
        model.role = entity.role
        model.is_active = entity.is_active
        model.failed_login_count = entity.failed_login_count
        model.last_login = entity.last_login
        
        return model

    # --- IUserRepository Interface Implementation ---

    def add(self, aggregate: User) -> None:
        model = self._to_model(aggregate)
        self.session.add(model)
        self.session.commit()

    def update(self, aggregate: User) -> None:
        model = self.session.query(UserModel).filter_by(id=aggregate.id).first()
        if model:
            model = self._to_model(aggregate, model)
            self.session.commit()

    def remove(self, aggregate: User) -> None:
        model = self.session.query(UserModel).filter_by(id=aggregate.id).first()
        if model:
            self.session.delete(model)
            self.session.commit()

    def get_by_id(self, id: str) -> Optional[User]:
        model = self.session.query(UserModel).filter_by(id=id).first()
        return self._to_entity(model)

    def get_by_username(self, username: str) -> Optional[User]:
        model = self.session.query(UserModel).filter_by(username=username).first()
        return self._to_entity(model)

    def get_by_email(self, email: str) -> Optional[User]:
        model = self.session.query(UserModel).filter_by(email=email).first()
        return self._to_entity(model)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        models = self.session.query(UserModel).offset(skip).limit(limit).all()
        return [self._to_entity(m) for m in models]

    def username_exists(self, username: str) -> bool:
        return self.session.query(UserModel).filter_by(username=username).count() > 0

    def email_exists(self, email: str) -> bool:
        return self.session.query(UserModel).filter_by(email=email).count() > 0
