from fastapi import Depends
from sqlalchemy.orm import Session

from .database import get_db
from .auth import get_current_user


def db_session():
    return Depends(get_db)


def current_user():
    return Depends(get_current_user)
