from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from .. import schemas, models
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(prefix="/borrow", tags=["Borrow"])


@router.post("/get/{book_id}", response_model=schemas.BorrowOut)
def borrow_book(book_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if not book.is_available:
        raise HTTPException(status_code=400, detail="Book is not available")

    borrow = models.Borrow(
        user_id=user.id,
        book_id=book.id,
    )

    book.is_available = False

    db.add(borrow)
    db.commit()
    db.refresh(borrow)

    return borrow


@router.post("/return/{book_id}", response_model=schemas.BorrowOut)
def return_book(book_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    borrow = (
        db.query(models.Borrow)
        .filter(
            models.Borrow.book_id == book_id,
            models.Borrow.user_id == user.id,
            models.Borrow.returned_at.is_(None),
        )
        .first()
    )

    if not borrow:
        raise HTTPException(status_code=400, detail="You have not borrowed this book")

    borrow.returned_at = datetime.utcnow()
    book.is_available = True

    db.commit()
    db.refresh(borrow)

    return borrow
