from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from datetime import date, timedelta
from typing import List
from app.models import BorrowRecord, Book, User
from app.data_base import get_session

router = APIRouter(prefix="/borrow", tags=["Borrow Records"])


# ✅ Borrow a Book
@router.post("/{book_id}/borrow")
def borrow_book(book_id: int, user_id: int, session: Session = Depends(get_session)):
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if book.status != "Available":
        raise HTTPException(status_code=400, detail="Book already borrowed")

    # Create borrow record
    record = BorrowRecord(
        user_id=user_id,
        book_id=book_id,
        borrowed_at=date.today(),
        due_at=date.today() + timedelta(days=14)
    )
    book.status = "Borrowed"

    session.add(record)
    session.add(book)
    session.commit()
    session.refresh(record)
    return record


# ✅ Return a Book
@router.post("/{book_id}/return")
def return_book(book_id: int, user_id: int, session: Session = Depends(get_session)):
    # Find the active borrow record
    record = session.exec(
        select(BorrowRecord)
        .where(BorrowRecord.book_id == book_id)
        .where(BorrowRecord.user_id == user_id)
        .where(BorrowRecord.returned_at.is_(None))
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Borrow record not found or already returned")

    record.returned_at = date.today()

    # Update book status
    book = session.get(Book, book_id)
    if book:
        book.status = "Available"

    session.add(record)
    session.add(book)
    session.commit()
    session.refresh(record)
    return {"message": "Book returned successfully", "record": record}


# ✅ View all borrow records
@router.get("/", response_model=List[BorrowRecord])
def get_all_records(session: Session = Depends(get_session)):
    records = session.exec(select(BorrowRecord)).all()
    return records
