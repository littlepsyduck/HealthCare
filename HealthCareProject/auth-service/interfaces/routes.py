"""
auth-service/interfaces/routes.py - FastAPI Routers
Maps HTTP REST endpoints to Application Services.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import os

from infrastructure.db import get_db
from infrastructure.repositories import SqlAlchemyUserRepository
from application.services import AuthService
from interfaces.schemas import UserRegisterReq, UserLoginReq, TokenResponse, UserResponse

# Import shared exception
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
try:
    from shared_ddd.base import DomainException, AuthorizationException
except ImportError:
    class DomainException(Exception): pass
    class AuthorizationException(DomainException): pass


router = APIRouter()
security = HTTPBearer()

JWT_SECRET = os.environ.get("JWT_SECRET", "secret123")


def get_auth_service(db: Session = Depends(get_db)):
    repo = SqlAlchemyUserRepository(db)
    return AuthService(user_repo=repo, jwt_secret=JWT_SECRET)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(req: UserRegisterReq, svc: AuthService = Depends(get_auth_service)):
    try:
        user = svc.register_user(
            username=req.username,
            email=req.email,
            password=req.password,
            fullname=req.fullname,
            phone=req.phone,
            role=req.role
        )
        return user
    except DomainException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/login", response_model=TokenResponse)
def login(req: UserLoginReq, svc: AuthService = Depends(get_auth_service)):
    try:
        result = svc.login(req.username, req.password)
        return result
    except AuthorizationException as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate")
def validate_token(credentials: HTTPAuthorizationCredentials = Depends(security), 
                   svc: AuthService = Depends(get_auth_service)):
    """Validate token and return its payload. Used by other microservices/API Gateway"""
    try:
        payload = svc.verify_token(credentials.credentials)
        return {"valid": True, "payload": payload}
    except AuthorizationException as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/me", response_model=UserResponse)
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), 
                     svc: AuthService = Depends(get_auth_service)):
    try:
        payload = svc.verify_token(credentials.credentials)
        user_id = payload.get("sub")
        user = svc.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    except AuthorizationException as e:
        raise HTTPException(status_code=401, detail=str(e))
