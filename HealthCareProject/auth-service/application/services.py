"""
auth-service/application/services.py - Application Services (CQRS Handlers)
Orchestrates domain objects and repositories to fulfill use cases.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import jwt

from domain.entities import User
from domain.repositories import IUserRepository
from domain.events import TokenIssued

# Import shared event publisher
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import DomainEventPublisher, DomainException, AuthorizationException
except ImportError:
    class DomainEventPublisher:
        @classmethod
        def publish(cls, evt): pass
    class DomainException(Exception): pass
    class AuthorizationException(DomainException): pass


class AuthService:
    """Application service for Authentication & User Registration"""

    def __init__(self, user_repo: IUserRepository, jwt_secret: str, jwt_expiry_hours: int = 24):
        self.user_repo = user_repo
        self.jwt_secret = jwt_secret
        self.jwt_expiry_hours = jwt_expiry_hours

    def register_user(self, username: str, email: str, password: str, 
                      fullname: str, phone: str = "", role: str = "customer") -> User:
        """Use Case: Register a new user"""
        
        if self.user_repo.username_exists(username):
            raise DomainException(f"Username '{username}' is already taken")
            
        if self.user_repo.email_exists(email):
            raise DomainException(f"Email '{email}' is already registered")

        user = User.register(
            username=username,
            email=email,
            password=password,
            fullname=fullname,
            phone=phone,
            role=role
        )

        self.user_repo.add(user)
        
        # Publish domain events
        for event in user.get_events():
            DomainEventPublisher.publish(event)
        user.clear_events()

        return user

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """Use Case: Authenticate user and generate JWT"""
        
        user = self.user_repo.get_by_username(username)
        if not user:
            raise AuthorizationException("Invalid username or password")

        if not user.verify_password(password):
            self.user_repo.update(user)
            # Publish failed login / account locked events
            for event in user.get_events():
                DomainEventPublisher.publish(event)
            user.clear_events()
            raise AuthorizationException("Invalid username or password")

        # Update last login
        user.last_login = datetime.utcnow()
        self.user_repo.update(user)
        
        for event in user.get_events():
            DomainEventPublisher.publish(event)
        user.clear_events()

        # Generate JWT
        token = self._generate_jwt(user)
        
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
                "fullname": user.fullname
            }
        }

    def verify_token(self, token: str) -> Dict[str, Any]:
        """Use Case: Validate JWT token"""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            raise AuthorizationException("Token has expired")
        except jwt.InvalidTokenError:
            raise AuthorizationException("Invalid token")

    def _generate_jwt(self, user: User) -> str:
        """Internal helper to generate JWT token"""
        expiration = datetime.utcnow() + timedelta(hours=self.jwt_expiry_hours)
        
        payload = {
            "sub": user.id,
            "username": user.username,
            "role": user.role,
            "exp": expiration,
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(payload, self.jwt_secret, algorithm="HS256")
        return token
