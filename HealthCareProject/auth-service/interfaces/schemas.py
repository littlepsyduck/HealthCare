"""
auth-service/interfaces/schemas.py - Pydantic Schemas for API requests/responses
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserRegisterReq(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    fullname: str
    phone: Optional[str] = ""
    role: Optional[str] = "customer"

class UserLoginReq(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    fullname: str
    role: str
    is_active: bool

    class Config:
        orm_mode = True
