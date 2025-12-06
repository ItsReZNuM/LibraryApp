from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from .. import schemas, models
from ..database import get_db
from ..auth import require_role, get_current_user

router = APIRouter(prefix="/books", tags=["Books"])


@router.post("/", response_model=schemas.BookOut)
def create_book(
    book_in: schemas.BookCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_role(models.UserRole.author, models.UserRole.admin)),
):
    book = models.Book(
        title=book_in.title,
        description=book_in.description,
        author_id=user.id,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@router.get("/", response_model=List[schemas.BookOut])
def list_books(
    db: Session = Depends(get_db),
    author_id: Optional[int] = None,
    is_available: Optional[bool] = None,
):
    query = db.query(models.Book)

    if author_id is not None:
        query = query.filter(models.Book.author_id == author_id)

    if is_available is not None:
        query = query.filter(models.Book.is_available == is_available)

    return query.all()


@router.get("/{book_id}", response_model=schemas.BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.put("/{book_id}", response_model=schemas.BookOut)
def update_book(
    book_id: int,
    book_in: schemas.BookUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if user.role != models.UserRole.admin and user.id != book.author_id:
        raise HTTPException(status_code=403, detail="You cannot edit this book")

    for key, value in book_in.dict(exclude_unset=True).items():
        setattr(book, key, value)

    db.commit()
    db.refresh(book)
    return book


@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if user.role != models.UserRole.admin and book.author_id != user.id:
        raise HTTPException(status_code=403, detail="You cannot delete this book")

    db.delete(book)
    db.commit()

    return {"message": "Book deleted successfully"}
