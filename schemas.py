from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from .models import UserRole


# -------- Users --------

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str
    role: UserRole = UserRole.reader


class UserOut(UserBase):
    id: int
    role: UserRole
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None
    role: Optional[UserRole] = None


# -------- Books --------

class BookBase(BaseModel):
    title: str
    description: Optional[str] = None


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_available: Optional[bool] = None


class BookOut(BookBase):
    id: int
    author_id: int
    is_available: bool

    class Config:
        from_attributes = True


# -------- Borrow --------

class BorrowOut(BaseModel):
    id: int
    user_id: int
    book_id: int
    borrowed_at: datetime
    returned_at: Optional[datetime]

    class Config:
        from_attributes = True
